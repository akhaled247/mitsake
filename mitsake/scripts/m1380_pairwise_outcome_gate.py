"""M1380: train a small antisymmetric gate on M1379 terminal pairs."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
from scrabble_engine.evaluate import equity, exposure_penalty, leave_value, remaining_letters  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
import m1243_spatial_value as base  # noqa: E402
import m1379_spatial_transfer_confirmation as teacher  # noqa: E402
from m1373_spatial_outcome import OutcomeSpatialValueNet  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1380_pairwise_outcome_gate_preregistration.md"
SOURCE_FREEZE = EXP / "M1380_source_freeze.json"
MODEL_OUT = EXP / "M1380_pairwise_gate_model.json"
TRAIN_PROGRESS = EXP / "M1380_training_rows.jsonl"
TRAIN_RESULTS = EXP / "M1379_results.json"
TRAIN_ACTIONS = EXP / "M1379_results_actions_locked.json"
TRAIN_SEED_START = 137920000
TRAIN_N = 1344
BOOTSTRAP_SEED = 138020001
LEXICON: Lexicon | None = None
OUTCOME_MODEL: OutcomeSpatialValueNet | None = None


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha(payload: object) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load_frozen_inputs(*, require_gate_model: bool) -> dict[str, Any]:
    if not PREREG.is_file() or not SOURCE_FREEZE.is_file():
        raise FileNotFoundError("M1380 preregistration/source freeze is missing")
    freeze = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["hashes"].items():
        if file_sha(ROOT / relative).lower() != str(expected).lower():
            raise ValueError(f"M1380 source hash mismatch: {relative}")
    if freeze.get("training_model_sha256") != "5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31":
        raise ValueError("unexpected M1373 teacher model hash")
    if require_gate_model:
        expected = freeze.get("pairwise_gate_model_sha256")
        if not expected or file_sha(MODEL_OUT).lower() != expected.lower():
            raise ValueError("M1380 pairwise gate model hash mismatch")
    return freeze


def load_teacher() -> None:
    global LEXICON, OUTCOME_MODEL
    fit = json.loads(teacher.FIT.read_text(encoding="utf-8"))
    meta = fit["models"][teacher.MODEL_NAME]
    model_path = Path(meta["path"])
    if file_sha(model_path).lower() != meta["sha256"].lower():
        raise ValueError("frozen M1373 teacher model hash mismatch")
    lex_path = default_lexicon_path()
    LEXICON = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    teacher.LEXICON = LEXICON
    torch.set_num_threads(4)
    OUTCOME_MODEL = OutcomeSpatialValueNet().cpu()
    payload = torch.load(model_path, map_location="cpu", weights_only=True)
    OUTCOME_MODEL.load_state_dict(payload["state_dict"])
    OUTCOME_MODEL.eval()


def context_vector(root: dict[str, Any]) -> np.ndarray:
    game = root["game"]
    view = game.public_view()
    rack = [tile.token().upper() for tile in view.rack]
    style = int(root["style"])
    return np.asarray([
        (int(view.scores[view.player]) - int(view.scores[1 - view.player])) / 300.0,
        int(view.bag_count) / 100.0,
        int(root["ply"]) / 40.0,
        rack.count("?") / 2.0,
        sum(tile in "AEIOU" for tile in rack) / 7.0,
        view.board.tile_count() / 50.0,
        float(style == 0), float(style == 1), float(style == 2),
    ], dtype=np.float64)


def action_vector(view, move) -> np.ndarray:
    rack = list(view.rack)
    leave = remaining_letters(rack, move.placements)
    return np.asarray([
        float(move.score),
        float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)),
        float(leave_value(leave, lexicon_name=view.lexicon.name)),
        float(exposure_penalty(view.board, move.placements)),
        float(len(move.placements)),
        float(len(move.placements) == 7),
        float(sum(tile in "AEIOU" for tile in leave)),
        float(leave.count("?")),
        float(leave.count("S")),
        float(sum(tile not in "AEIOU?" for tile in leave)),
    ], dtype=np.float64)


def pair_features(root: dict[str, Any], baseline, candidate) -> np.ndarray:
    view = root["game"].public_view()
    delta = action_vector(view, candidate) - action_vector(view, baseline)
    ctx = context_vector(root)
    result = (delta[:, None] * ctx[None, :]).reshape(-1)
    if not np.all(np.isfinite(result)):
        raise ValueError("non-finite pair feature")
    return result


def move_id(move) -> str:
    return json.dumps(move.placement_key(), separators=(",", ":"))


def load_model() -> tuple[np.ndarray, np.ndarray]:
    model = json.loads(MODEL_OUT.read_text(encoding="utf-8"))
    return np.asarray(model["rms"], dtype=np.float64), np.asarray(model["coefficients"], dtype=np.float64)


def gate_score(features: np.ndarray, rms: np.ndarray, coefficients: np.ndarray) -> float:
    return float(np.dot(features / rms, coefficients))


def train_model() -> None:
    global LEXICON, OUTCOME_MODEL
    if MODEL_OUT.exists():
        raise FileExistsError(MODEL_OUT)
    load_frozen_inputs(require_gate_model=False)
    load_teacher()
    results = json.loads(TRAIN_RESULTS.read_text(encoding="utf-8"))
    lock = json.loads(TRAIN_ACTIONS.read_text(encoding="utf-8"))
    if results.get("stage") != "paired_terminal_complete" or len(results.get("roots", [])) != TRAIN_N:
        raise ValueError("M1379 training result is incomplete")
    locked = {int(row["seed"]): row for row in lock["roots"]}
    result_rows = {int(row["seed"]): row for row in results["roots"]}
    records: list[dict[str, Any]] = []
    if TRAIN_PROGRESS.exists():
        with TRAIN_PROGRESS.open(encoding="utf-8") as source:
            records = [json.loads(line) for line in source if line.strip()]
        if len(records) > TRAIN_N:
            raise ValueError("M1380 training progress exceeds frozen seed block")
        for index, record in enumerate(records):
            seed = TRAIN_SEED_START + index
            old = locked[seed]
            outcome = result_rows[seed]
            target = float(outcome["candidate_mp_actor"]) - float(outcome["baseline_mp_actor"])
            if (record.get("seed") != seed or record.get("public_root_hash") != old["public_root_hash"]
                    or record.get("target") != target or record.get("baseline_action") != old["baseline_action"]
                    or record.get("candidate_action") != old["candidate_action"]
                    or len(record.get("features", [])) != 90):
                raise ValueError(f"M1380 training progress audit failed at seed {seed}")
    mode = "a" if TRAIN_PROGRESS.exists() else "x"
    started = time.perf_counter()
    with TRAIN_PROGRESS.open(mode, encoding="utf-8", newline="\n") as progress:
      for index in range(len(records), TRAIN_N):
        seed = TRAIN_SEED_START + index
        outcome = result_rows[seed]
        root = teacher.find_root(seed, TRAIN_SEED_START, OUTCOME_MODEL, LEXICON)
        if root is None:
            raise ValueError(f"M1379 root not reproduced at {seed}")
        old = locked[seed]
        if (root["public_root_hash"] != old["public_root_hash"]
                or move_id(root["baseline_move"]) != old["baseline_action"]
                or move_id(root["candidate_move"]) != old["candidate_action"]):
            raise ValueError(f"M1379 public root/action replay mismatch at {seed}")
        target = float(outcome["candidate_mp_actor"]) - float(outcome["baseline_mp_actor"])
        features = pair_features(root, root["baseline_move"], root["candidate_move"])
        reversed_features = pair_features(root, root["candidate_move"], root["baseline_move"])
        if not np.allclose(features, -reversed_features, rtol=0.0, atol=1e-12):
            raise ValueError("pair feature swap antisymmetry failed")
        record = {"seed": seed, "public_root_hash": root["public_root_hash"],
                  "baseline_action": old["baseline_action"], "candidate_action": old["candidate_action"],
                  "features": features.tolist(), "target": target}
        progress.write(json.dumps(record, allow_nan=False) + "\n")
        progress.flush()
        records.append(record)
    x = np.asarray([row["features"] for row in records], dtype=np.float64)
    y = np.asarray([row["target"] for row in records], dtype=np.float64)
    nonzero_pos = int(np.sum(y > 0))
    nonzero_neg = int(np.sum(y < 0))
    if nonzero_pos < 40 or nonzero_neg < 40:
        raise ValueError(f"pairwise label support too small: positive={nonzero_pos}, negative={nonzero_neg}")
    rms = np.sqrt(np.mean(x * x, axis=0))
    rms[rms < 1e-9] = 1.0
    z = x / rms
    gram = z.T @ z
    coefficients = np.linalg.solve(gram + np.eye(z.shape[1], dtype=np.float64), z.T @ y)
    prediction = z @ coefficients
    payload = {
        "experiment": "M1380", "model": "pairwise_ridge_delta_mp_v1",
        "training_experiment": "M1379", "training_roots": TRAIN_N,
        "nonzero_positive_labels": nonzero_pos, "nonzero_negative_labels": nonzero_neg,
        "fixed_ridge_lambda": 1.0, "feature_count": int(x.shape[1]),
        "rms": rms.tolist(), "coefficients": coefficients.tolist(),
        "training_mean_target": float(y.mean()), "training_rmse": float(np.sqrt(np.mean((prediction - y) ** 2))),
        "training_gate_rate": float(np.mean(prediction > 0)),
        "training_source_sha256": {"results": file_sha(TRAIN_RESULTS), "actions": file_sha(TRAIN_ACTIONS)},
        "model_sha256_excluded_self": None,
        "elapsed_seconds": time.perf_counter() - started,
    }
    MODEL_OUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k not in ("rms", "coefficients")}, indent=2))


def terminal_scores(root: dict[str, Any], move) -> tuple[list[int], float]:
    branch = teacher.clone_game(root["game"])
    branch.apply(move)
    return teacher.finish_branch(branch, int(root["ply"]), int(root["style"]),
                                 root["continuation_rng_state"], LEXICON)


def audit_fresh_roots(roots: list[dict[str, Any]]) -> dict[str, int]:
    training_lock = json.loads(TRAIN_ACTIONS.read_text(encoding="utf-8"))
    train_hashes = {row["public_root_hash"] for row in training_lock["roots"]}
    hashes = {root["public_root_hash"] for root in roots}
    if len(hashes) != len(roots) or hashes & train_hashes:
        raise ValueError("M1380 root hash duplicate or overlap with M1379 training")
    board_hashes: set[str] = set()
    for split in ("train", "validation", "heldout"):
        path = EXP / f"M1373_{split}.jsonl"
        with path.open(encoding="utf-8") as source:
            for line in source:
                payload = json.loads(line)
                for state in payload.get("rows", []):
                    board = state.get("board")
                    if isinstance(board, str):
                        board_hashes.add(hashlib.sha256(board.encode()).hexdigest())
    fresh_board_hashes = {hashlib.sha256(teacher.board_text(root["game"]).encode()).hexdigest() for root in roots}
    overlap = fresh_board_hashes & board_hashes
    if overlap:
        raise ValueError(f"M1380 board overlap with M1373 data: {len(overlap)}")
    return {"m1379_training_root_overlap": 0, "m1379_training_roots": len(train_hashes),
            "m1373_board_overlap": 0, "m1373_boards_audited": len(board_hashes),
            "m1380_roots_audited": len(roots)}


def evaluate(args: argparse.Namespace) -> None:
    global LEXICON, OUTCOME_MODEL
    freeze = load_frozen_inputs(require_gate_model=True)
    load_teacher()
    rms, coefficients = load_model()
    root_started = time.perf_counter()
    roots: list[dict[str, Any]] = []
    for seed in range(args.seed_start, args.seed_start + args.games):
        root = teacher.find_root(seed, args.seed_start, OUTCOME_MODEL, LEXICON)
        if root is None:
            continue
        features = pair_features(root, root["baseline_move"], root["candidate_move"])
        prediction = gate_score(features, rms, coefficients)
        gate_move = root["candidate_move"] if prediction > 0.0 else root["baseline_move"]
        root["gate_move"] = gate_move
        root["gate_prediction"] = prediction
        roots.append(root)
    overlap = audit_fresh_roots(roots)
    actions_path = args.output.with_name(args.output.stem + "_actions_locked.json")
    if actions_path.exists():
        raise FileExistsError(actions_path)
    action_rows = [{
        "seed": int(root["seed"]), "style": int(root["style"]), "ply": int(root["ply"]),
        "public_root_hash": root["public_root_hash"],
        "baseline_action": move_id(root["baseline_move"]),
        "teacher_action": move_id(root["candidate_move"]),
        "gate_action": move_id(root["gate_move"]),
        "gate_prediction": float(root["gate_prediction"]),
        "gate_changed": root["gate_move"] != root["baseline_move"],
        "decision_ms": float(root["decision_ms"]),
        "prefix_chooser_ms": float(root["prefix_chooser_ms"]),
        "baseline_root_ms": float(root["baseline_root_ms"]),
    } for root in roots]
    actions_path.write_text(json.dumps({"experiment": "M1380", "stage": "actions_locked",
        "seed_start": args.seed_start, "games_requested": args.games, "root_overlap_audit": overlap,
        "gate_model_sha256": file_sha(MODEL_OUT), "roots": action_rows}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    latencies = [float(root["decision_ms"]) for root in roots]
    changed = sum(root["gate_move"] != root["baseline_move"] for root in roots)
    if args.mode == "pilot":
        result = {"experiment": "M1380", "stage": "pilot_complete", "roots": len(roots),
                  "changed": changed, "gate_rate": changed / len(roots) if roots else None,
                  "latency_p95_ms": float(np.percentile(latencies, 95)) if latencies else None,
                  "latency_max_ms": max(latencies, default=None), "terminal_outcomes_opened": False,
                  "root_overlap_audit": overlap, "gate_model_sha256": file_sha(MODEL_OUT),
                  "elapsed_seconds": time.perf_counter() - root_started}
        args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2, allow_nan=False))
        return

    if args.mode != "confirm":
        raise ValueError(args.mode)
    if len(roots) != args.games:
        raise ValueError(f"incomplete confirm root set: {len(roots)}/{args.games}")
    progress_path = args.output.with_name(args.output.stem + "_progress.jsonl")
    if progress_path.exists():
        raise FileExistsError(progress_path)
    progress = progress_path.open("x", encoding="utf-8", newline="\n")
    rows = []
    for root in roots:
        actor = int(root["actor"])
        base_scores, base_ms = terminal_scores(root, root["baseline_move"])
        if root["candidate_move"] == root["baseline_move"]:
            teacher_scores, teacher_ms = base_scores, base_ms
        else:
            teacher_scores, teacher_ms = terminal_scores(root, root["candidate_move"])
        gate_is_teacher = root["gate_move"] == root["candidate_move"]
        gate_scores, gate_ms = (teacher_scores, teacher_ms) if gate_is_teacher else (base_scores, base_ms)
        base_diff = int(base_scores[actor] - base_scores[1 - actor])
        teacher_diff = int(teacher_scores[actor] - teacher_scores[1 - actor])
        gate_diff = int(gate_scores[actor] - gate_scores[1 - actor])
        row = {"seed": int(root["seed"]), "public_root_hash": root["public_root_hash"],
               "style": int(root["style"]), "gate_changed": bool(root["gate_move"] != root["baseline_move"]),
               "teacher_changed": bool(root["candidate_move"] != root["baseline_move"]),
               "gate_prediction": float(root["gate_prediction"]),
               "baseline_spread": base_diff, "teacher_spread": teacher_diff, "gate_spread": gate_diff,
               "baseline_mp": teacher.match_points(base_diff), "teacher_mp": teacher.match_points(teacher_diff),
               "gate_mp": teacher.match_points(gate_diff), "decision_ms": float(root["decision_ms"]),
               "game_total_ms_baseline": float(root["prefix_chooser_ms"] + root["baseline_root_ms"] + base_ms),
               "game_total_ms_gate": float(root["prefix_chooser_ms"] + root["decision_ms"] + gate_ms)}
        rows.append(row)
        progress.write(json.dumps(row, allow_nan=False) + "\n")
        progress.flush()
    progress.close()
    gate_delta = np.asarray([row["gate_mp"] - row["baseline_mp"] for row in rows], dtype=np.float64)
    teacher_delta = np.asarray([row["teacher_mp"] - row["baseline_mp"] for row in rows], dtype=np.float64)
    boot_rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.asarray([np.mean(boot_rng.choice(gate_delta, size=len(gate_delta), replace=True)) for _ in range(20000)])
    ci = [float(v) for v in np.percentile(boot, [2.5, 97.5])]
    lat = np.asarray([row["decision_ms"] for row in rows], dtype=np.float64)
    changed_count = sum(row["gate_changed"] for row in rows)
    result = {"experiment": "M1380", "stage": "terminal_complete", "seed_start": args.seed_start,
              "games_requested": args.games, "eligible_roots": len(rows), "gate_changed": changed_count,
              "gate_change_rate": changed_count / len(rows),
              "gate_mean_mp_delta": float(gate_delta.mean()), "gate_mp_ci95": ci,
              "teacher_mean_mp_delta": float(teacher_delta.mean()),
              "baseline_wdl": {"W": sum(row["baseline_mp"] == 1 for row in rows),
                               "D": sum(row["baseline_mp"] == .5 for row in rows),
                               "L": sum(row["baseline_mp"] == 0 for row in rows)},
              "gate_wdl": {"W": sum(row["gate_mp"] == 1 for row in rows),
                           "D": sum(row["gate_mp"] == .5 for row in rows),
                           "L": sum(row["gate_mp"] == 0 for row in rows)},
              "mean_spread_delta": float(np.mean([row["gate_spread"] - row["baseline_spread"] for row in rows])),
              "latency_ms": {"p50": float(np.percentile(lat, 50)), "p95": float(np.percentile(lat, 95)), "max": float(lat.max())},
              "game_total_chooser_ms": {"baseline_mean": float(np.mean([r["game_total_ms_baseline"] for r in rows])),
                                        "gate_mean": float(np.mean([r["game_total_ms_gate"] for r in rows])),
                                        "baseline_p95": float(np.percentile([r["game_total_ms_baseline"] for r in rows], 95)),
                                        "gate_p95": float(np.percentile([r["game_total_ms_gate"] for r in rows], 95))},
              "root_overlap_audit": overlap, "gate_model_sha256": file_sha(MODEL_OUT),
              "advance": bool(changed_count / len(rows) >= .05 and gate_delta.mean() >= .02 and ci[0] > 0),
              "bootstrap_seed": BOOTSTRAP_SEED, "elapsed_seconds": time.perf_counter() - root_started,
              "rows": rows}
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2, allow_nan=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("fit", "pilot", "confirm"), required=True)
    parser.add_argument("--seed-start", type=int, default=0)
    parser.add_argument("--games", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.mode == "fit":
        train_model()
    else:
        if args.output is None or args.output.exists():
            raise FileExistsError("M1380 output path must be supplied and unused")
        load_frozen_inputs(require_gate_model=True)
        evaluate(args)


if __name__ == "__main__":
    main()
