"""One-shot label release and calibration analysis for M697."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-697_retry3_implementation_freeze.json"
OBSERVATIONS = EXP / "M-697_synthetic_observations.jsonl"
OBS_MANIFEST = EXP / "M-697_observation_manifest.json"
TEMPERATURES = (4.0, 8.0)
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 69720261117


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def brier(probabilities: list[float], rack: str) -> float:
    from scrabble_engine.tiles import LETTERS

    actual = Counter("?" if tile == "?" else tile for tile in rack)
    rack_size = len(rack)
    if len(probabilities) != len(LETTERS) + 1 or rack_size != 7:
        raise AssertionError("invalid M697 composition vector or rack label")
    if abs(sum(probabilities) - 1.0) > 1e-8:
        raise AssertionError("M697 predicted tile distribution is not normalized")
    return sum((probabilities[i] - actual[token] / rack_size) ** 2
               for i, token in enumerate((*LETTERS, "?"))) / len(probabilities)


def bootstrap_ci(values: list[float]) -> tuple[float, float]:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    array = np.asarray(values, dtype=float)
    samples = np.empty(BOOTSTRAP_REPS, dtype=float)
    for i in range(BOOTSTRAP_REPS):
        samples[i] = float(np.mean(rng.choice(array, size=len(array), replace=True)))
    lo, hi = np.quantile(samples, [0.025, 0.975])
    return float(lo), float(hi)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    suffix = "development" if args.split == "development" else "heldout"
    action_labels_path = EXP / f"M-697_{suffix}_synthetic_action_labels.jsonl"
    output = EXP / f"M-697_{suffix}_analysis.json"
    gate_path = EXP / "M-697_development_gate.json"
    if output.exists() or (args.split == "development" and gate_path.exists()):
        raise SystemExit(f"M697 {suffix} analysis is write-once")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    obs_manifest = json.loads(OBS_MANIFEST.read_text(encoding="utf-8"))
    for item in freeze.get("frozen_files", []):
        frozen_path = Path(item["path"])
        if not frozen_path.is_absolute():
            frozen_path = ROOT / frozen_path
        if not frozen_path.is_file() or digest(frozen_path) != item["sha256"]:
            raise SystemExit(f"M697 frozen source/input changed before label release: {frozen_path}")
    if (freeze.get("status") != "FROZEN_PRE_COLLECTION"
            or obs_manifest.get("status") != "COMPLETE"
            or digest(OBSERVATIONS) != obs_manifest["public_observations"]["sha256"]
            or digest(action_labels_path) != obs_manifest["private_action_labels"][args.split]["sha256"]):
        raise SystemExit("M697 collection/observation artifacts failed hash verification")
    if args.split == "heldout":
        if not gate_path.is_file():
            raise SystemExit("heldout labels remain sealed until development feasibility passes")
        gate = json.loads(gate_path.read_text(encoding="utf-8"))
        if gate.get("status") != "PASS_FEASIBILITY" or gate.get("source_freeze_sha256") != digest(FREEZE):
            raise SystemExit("M697 development feasibility gate failed")

    predictions_path = EXP / f"M-697_{suffix}_predictions.jsonl"
    prediction_manifest_path = EXP / f"M-697_{suffix}_prediction_manifest.json"
    prediction_manifest = json.loads(prediction_manifest_path.read_text(encoding="utf-8"))
    if (prediction_manifest.get("status") != "COMPLETE"
            or prediction_manifest.get("source_freeze_sha256") != digest(FREEZE)
            or prediction_manifest.get("predictions", {}).get("sha256") != digest(predictions_path)):
        raise SystemExit("M697 predictions were not frozen from the registered sources")

    observation_rows = [json.loads(line) for line in OBSERVATIONS.read_text(encoding="utf-8").splitlines()
                        if json.loads(line)["split"] == args.split]
    prediction_rows = [json.loads(line) for line in predictions_path.read_text(encoding="utf-8").splitlines()]
    label_rows = [json.loads(line) for line in action_labels_path.read_text(encoding="utf-8").splitlines()]
    if any(row["split"] != args.split for row in label_rows):
        raise AssertionError("M697 split-specific label file contains another split")
    labels = {row["observation_id"]: row for row in label_rows}
    if len(labels) != len(label_rows):
        raise AssertionError("duplicate M697 hidden action labels")
    if set(labels) != {row["observation_id"] for row in observation_rows}:
        raise AssertionError("M697 hidden labels do not exactly cover public observations")
    if len(prediction_rows) != len(observation_rows):
        raise AssertionError("M697 prediction coverage mismatch")
    pred_by_id = {row["observation_id"]: row for row in prediction_rows}
    if len(pred_by_id) != len(prediction_rows) or set(pred_by_id) != {
            row["observation_id"] for row in observation_rows}:
        raise AssertionError("M697 prediction IDs differ from registered public observations")

    # Validate all released labels, board/action legality, and profile pairing before scoring.
    from scripts.m697_generate_observations import board_from_rows, rack_from_token
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import Move, generate_plays
    from scrabble_engine.rules import Placement

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    by_state: dict[str, list[dict]] = defaultdict(list)
    observation_by_id = {row["observation_id"]: row for row in observation_rows}
    for observation_id, prediction in pred_by_id.items():
        observation = observation_by_id[observation_id]
        label = labels[observation_id]
        if label["state_id"] != observation["state_id"] or len(label["rack"]) != 7:
            raise AssertionError(("rack label identity/size", observation_id))
        if label["style"] not in ("equity_t4", "equity_t8"):
            raise AssertionError(("unknown generated style", observation_id))
        board = board_from_rows(observation["board"])
        rack = rack_from_token(label["rack"])
        unseen = Counter(observation["unseen"])
        rack_counts = Counter("?" if tile.is_blank else tile.letter for tile in rack)
        if rack_counts - unseen:
            raise AssertionError(("rack not contained in public unseen pool", observation_id))
        legal = generate_plays(board, rack, lexicon)
        move = Move(kind="play", placements=tuple(
            Placement(int(r), int(c), str(letter), bool(blank))
            for r, c, letter, blank in observation["move_placements"]
        ), score=int(observation["move_score"]))
        if (not legal
                or not any(item.placement_key() == move.placement_key() for item in legal)):
            raise AssertionError(("generated action replay/legal support mismatch", observation_id))
        by_state[observation["state_id"]].append({
            "observation": observation, "prediction": prediction, "label": label,
        })

    if any(len(rows) != 2 or {row["label"]["style"] for row in rows} != {"equity_t4", "equity_t8"}
           for rows in by_state.values()):
        raise AssertionError("M697 paired-style cluster integrity failed")
    for state_id, rows in by_state.items():
        observations = [row["observation"] for row in rows]
        if (rows[0]["label"]["rack"] != rows[1]["label"]["rack"]
                or len({row["label"]["source_seed"] for row in rows}) != 1
                or len({row["bag_count"] for row in observations}) != 1
                or len({row["split"] for row in observations}) != 1
                or any(row["state_id"] != state_id for row in observations)):
            raise AssertionError(("M697 paired observation/rack integrity failed", state_id))
    expected_states = 40 if args.split == "development" else 60
    if len(by_state) != expected_states:
        raise AssertionError(("M697 split state count", args.split, len(by_state), expected_states))

    state_results = []
    for state_id, rows in sorted(by_state.items()):
        scores = []
        by_style = {}
        bag_count = int(rows[0]["observation"]["bag_count"])
        source_seed = int(rows[0]["label"]["source_seed"])
        for row in rows:
            label = row["label"]
            prediction = row["prediction"]
            rack = label["rack"]
            treatment_score = brier(prediction["treatment_tile_probabilities"], rack)
            baseline_score = brier(prediction["t4_tile_probabilities"], rack)
            uniform_score = brier(prediction["uniform_tile_probabilities"], rack)
            oracle_vector = prediction[f"oracle_{label['style']}_tile_probabilities"]
            oracle_score = brier(oracle_vector, rack)
            delta = treatment_score - baseline_score
            scores.append({"treatment": treatment_score, "t4": baseline_score,
                           "uniform": uniform_score, "oracle": oracle_score, "delta": delta})
            by_style[label["style"]] = delta
        state_results.append({
            "state_id": state_id, "source_seed": source_seed, "bag_count": bag_count,
            "mean_treatment_brier": float(np.mean([x["treatment"] for x in scores])),
            "mean_t4_brier": float(np.mean([x["t4"] for x in scores])),
            "mean_uniform_brier": float(np.mean([x["uniform"] for x in scores])),
            "mean_known_style_oracle_brier": float(np.mean([x["oracle"] for x in scores])),
            "mean_gain_treatment_minus_t4": float(np.mean([x["delta"] for x in scores])),
            "style_gains": by_style,
        })
    state_deltas = [row["mean_gain_treatment_minus_t4"] for row in state_results]
    mean_gain = float(np.mean(state_deltas))
    ci = bootstrap_ci(state_deltas) if args.split == "heldout" else None
    type_means = {
        style: float(np.mean([row["style_gains"][style] for row in state_results]))
        for style in ("equity_t4", "equity_t8")
    }
    coverage = Counter(row["bag_count"] for row in state_results)
    timings = [float(row["elapsed_ms"]) for row in prediction_rows]
    coverage_pass = (len(state_results) >= 30 and all(coverage[bag] >= 10 for bag in (1, 2, 3))
                     and len({row["source_seed"] for row in state_results}) >= 15)
    runtime_pass = (bool(timings) and max(timings) <= 2000.0
                    and sum(value <= 1200.0 for value in timings) / len(timings) >= 0.90)
    integrity_pass = True  # all hash, pair, physical-rack, and legal-replay checks above passed
    if args.split == "development":
        status = "PASS_FEASIBILITY" if coverage_pass and runtime_pass and integrity_pass else "INFEASIBLE"
        result = {
            "experiment_id": "M-697", "stage": "development_feasibility",
            "status": status,
            "interpretation": "development Brier is descriptive only; no model/threshold selection",
            "states": len(state_results), "observations": len(prediction_rows),
            "bag_count_coverage": dict(sorted(coverage.items())),
            "coverage_pass": coverage_pass, "runtime_pass": runtime_pass,
            "integrity_pass": integrity_pass, "mean_brier_gain_descriptive": mean_gain,
            "type_stratum_gain_descriptive": type_means,
            "source_freeze_sha256": digest(FREEZE),
            "prediction_manifest_sha256": digest(prediction_manifest_path),
            "analysis_rows": state_results,
        }
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        gate = {"experiment_id": "M-697", "status": status,
                "source_freeze_sha256": digest(FREEZE),
                "development_analysis_sha256": digest(output),
                "coverage_pass": coverage_pass, "runtime_pass": runtime_pass,
                "integrity_pass": integrity_pass}
        gate_path.write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(gate, indent=2))
        return 0 if status == "PASS_FEASIBILITY" else 1

    coverage_pass = coverage_pass and len(state_results) >= 30
    pass_gain = mean_gain <= -0.00001 and ci is not None and ci[1] < 0.0
    type_guard = all(value <= 0.00010 for value in type_means.values())
    evidence_against = ci is not None and ci[0] > -0.00001
    if not coverage_pass or not runtime_pass:
        status = "INFEASIBLE"
    elif pass_gain and type_guard:
        status = "PASS_JOINT_PROFILE_RACK_CALIBRATION"
    elif evidence_against:
        status = "EVIDENCE_AGAINST_USEFUL_GAIN"
    else:
        status = "INCONCLUSIVE"
    result = {
        "experiment_id": "M-697", "stage": "heldout_confirmation",
        "status": status,
        "interpretation": "controlled synthetic rack calibration only; no real-opponent or strength inference",
        "primary_mean_brier_gain_treatment_minus_t4": mean_gain,
        "state_cluster_bootstrap_95_ci": ci,
        "type_stratum_gain_treatment_minus_t4": type_means,
        "mean_treatment_minus_uniform_brier": float(np.mean([
            row["mean_treatment_brier"] - row["mean_uniform_brier"] for row in state_results
        ])),
        "states": len(state_results), "observations": len(prediction_rows),
        "bag_count_coverage": dict(sorted(coverage.items())),
        "coverage_pass": coverage_pass, "runtime_pass": runtime_pass,
        "integrity_pass": integrity_pass,
        "bootstrap_replicates": BOOTSTRAP_REPS, "bootstrap_seed": BOOTSTRAP_SEED,
        "source_freeze_sha256": digest(FREEZE),
        "prediction_manifest_sha256": digest(prediction_manifest_path),
        "analysis_rows": state_results,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "analysis_rows"}, indent=2))
    return 0 if status == "PASS_JOINT_PROFILE_RACK_CALIBRATION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
