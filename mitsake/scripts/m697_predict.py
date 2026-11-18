"""Predict hidden rack composition from public paired actions (never reads labels)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OBSERVATIONS = EXP / "M-697_synthetic_observations.jsonl"
OBS_MANIFEST = EXP / "M-697_observation_manifest.json"
FREEZE = EXP / "M-697_retry3_implementation_freeze.json"
TEMPERATURES = (4.0, 8.0)
STYLE_PRIOR = (0.5, 0.5)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output = EXP / f"M-697_{args.split}_predictions.jsonl"
    run_manifest = EXP / f"M-697_{args.split}_prediction_manifest.json"
    if output.exists() or run_manifest.exists():
        raise SystemExit(f"M697 {args.split} predictor is write-once")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    observation_manifest = json.loads(OBS_MANIFEST.read_text(encoding="utf-8"))
    if (freeze.get("status") != "FROZEN_PRE_COLLECTION"
            or observation_manifest.get("status") != "COMPLETE"
            or digest(OBSERVATIONS) != observation_manifest["public_observations"]["sha256"]):
        raise SystemExit("M697 frozen public observations/runtime are invalid")
    if args.split == "heldout":
        gate_path = EXP / "M-697_development_gate.json"
        if not gate_path.is_file():
            raise SystemExit("heldout prediction is sealed until the development feasibility gate passes")
        gate = json.loads(gate_path.read_text(encoding="utf-8"))
        if gate.get("status") != "PASS_FEASIBILITY" or gate.get("source_freeze_sha256") != digest(FREEZE):
            raise SystemExit("M697 development feasibility gate did not pass")
    for item in freeze["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"]:
            raise SystemExit(f"frozen M697 source/input changed: {path}")

    from scrabble_engine.profile_rack_inference import (
        contract_rack_support_for_move, enumerate_physical_racks, infer_rack_tile_probabilities,
        native_equity_softmax_likelihoods,
    )
    from scrabble_engine.tiles import LETTERS
    from scripts.m697_generate_observations import board_from_rows
    from scrabble_engine.rules import Placement
    from scrabble_engine.moves import Move

    started = time.monotonic()
    observations = [json.loads(line) for line in OBSERVATIONS.read_text(encoding="utf-8").splitlines()]
    selected = [row for row in observations if row["split"] == args.split]
    if not selected:
        raise SystemExit(f"no M697 observations for split {args.split}")
    timings = []
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        for observation in selected:
            call_started = time.perf_counter()
            board = board_from_rows(observation["board"])
            move = Move(kind="play", placements=tuple(
                Placement(int(r), int(c), str(letter), bool(is_blank))
                for r, c, letter, is_blank in observation["move_placements"]
            ), score=int(observation["move_score"]))
            if (not move.placements or int(observation["bag_count"]) not in (1, 2, 3)
                    or int(observation["hidden_rack_size"]) != 7):
                raise AssertionError(("invalid M697 public observation", observation["observation_id"]))
            all_racks, all_rack_prior = enumerate_physical_racks(
                {str(k): int(v) for k, v in observation["unseen"].items()},
                int(observation["hidden_rack_size"]),
            )
            racks, rack_prior = contract_rack_support_for_move(
                all_racks, all_rack_prior, move
            )
            likelihoods = native_equity_softmax_likelihoods(
                board, racks, move, _default_lexicon(), TEMPERATURES
            )
            treatment, style_posterior, _, _ = infer_rack_tile_probabilities(
                racks, rack_prior, likelihoods, STYLE_PRIOR, int(observation["hidden_rack_size"])
            )
            baseline, _, _, _ = infer_rack_tile_probabilities(
                racks, rack_prior, tuple((row[0],) for row in likelihoods), (1.0,),
                int(observation["hidden_rack_size"]),
            )
            oracle_by_style = {}
            for index, style_name in enumerate(("equity_t4", "equity_t8")):
                oracle_by_style[style_name], _, _, _ = infer_rack_tile_probabilities(
                    racks, rack_prior, tuple((row[index],) for row in likelihoods), (1.0,),
                    int(observation["hidden_rack_size"]),
                )
            uniform, _, _, _ = infer_rack_tile_probabilities(
                racks, rack_prior, tuple((1.0,) for _ in racks), (1.0,),
                int(observation["hidden_rack_size"]),
            )
            elapsed_ms = (time.perf_counter() - call_started) * 1000.0
            timings.append(elapsed_ms)
            if elapsed_ms > 2000.0:
                raise TimeoutError(f"M697 hard posterior latency cap exceeded: {elapsed_ms:.2f}ms")
            row = {
                "schema_version": 1, "experiment_id": "M-697",
                "observation_id": observation["observation_id"],
                "state_id": observation["state_id"], "split": args.split,
                "bag_count": observation["bag_count"], "rack_hypotheses": len(racks),
                "rack_hypotheses_before_support_contraction": len(all_racks),
                "style_posterior": list(style_posterior),
                "treatment_tile_probabilities": list(treatment),
                "t4_tile_probabilities": list(baseline),
                "uniform_tile_probabilities": list(uniform),
                "oracle_t4_tile_probabilities": list(oracle_by_style["equity_t4"]),
                "oracle_t8_tile_probabilities": list(oracle_by_style["equity_t8"]),
                "elapsed_ms": elapsed_ms,
                "candidate_tile_order": [*LETTERS, "?"],
            }
            if (not all(math.isfinite(x) and 0.0 <= x <= 1.0
                        for probs in (treatment, baseline, uniform, style_posterior) for x in probs)
                    or abs(sum(treatment) - 1.0) > 1e-9
                    or abs(sum(baseline) - 1.0) > 1e-9
                    or abs(sum(uniform) - 1.0) > 1e-9):
                raise AssertionError(("invalid predicted probability vector", observation["observation_id"]))
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
    run_manifest_data = {
        "experiment_id": "M-697", "split": args.split, "status": "COMPLETE",
        "source_freeze_sha256": digest(FREEZE),
        "public_observation_manifest_sha256": digest(OBS_MANIFEST),
        "public_observations_sha256": digest(OBSERVATIONS),
        "prediction_rows": len(selected), "median_elapsed_ms": sorted(timings)[len(timings)//2],
        "p95_elapsed_ms": sorted(timings)[max(0, math.ceil(0.95 * len(timings)) - 1)],
        "max_elapsed_ms": max(timings), "total_elapsed_seconds": time.monotonic() - started,
        "predictions": {"path": str(output.relative_to(ROOT)), "sha256": digest(output),
                        "bytes": output.stat().st_size},
        "labels_read": False,
    }
    run_manifest.write_text(json.dumps(run_manifest_data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(run_manifest_data, indent=2))
    return 0


def _default_lexicon():
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    return get_cached_lexicon(str(default_lexicon_path()))


if __name__ == "__main__":
    raise SystemExit(main())
