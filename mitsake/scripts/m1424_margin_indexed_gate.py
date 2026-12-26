"""M1424: train/test a fixed margin-indexed antisymmetric pair-value gate."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
import m1379_spatial_transfer_confirmation as teacher  # noqa: E402
import m1380_pairwise_outcome_gate as pair  # noqa: E402

PREREG = EXP / "M1424_margin_indexed_gate_preregistration.md"
FREEZE = EXP / "M1424_source_freeze.json"
FREEZE_V2 = EXP / "M1424_source_freeze_v2.json"
SMOKE = EXP / "M1424_smoke.json"
MODEL = EXP / "M1424_model.json"
PILOT_LOCK = EXP / "M1424_pilot_actions_locked.json"
PILOT_RESULT = EXP / "M1424_pilot.json"
PILOT_LOCK_V2 = EXP / "M1424_pilot_actions_locked_v2.json"
PILOT_RESULT_V2 = EXP / "M1424_pilot_clock_audit.json"
MAIN_LOCK = EXP / "M1424_main_actions_locked.json"
PROGRESS = EXP / "M1424_main_progress.jsonl"
RESULT = EXP / "M1424_results.json"
TRAIN_START, TRAIN_N = 137920000, 1344
PILOT_START, PILOT_N = 142400001, 24
MAIN_START, MAIN_N = 142401001, 1344
SMOKE_SEED, BOOTSTRAP_SEED = 142499999, 142490001
GRID = tuple(range(-300, 301, 30))
LAMBDA = 1.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mp(margin: int) -> float:
    return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0


def check_inputs() -> None:
    old_freeze = json.loads(pair.SOURCE_FREEZE.read_text(encoding="utf-8-sig"))
    expected_model = old_freeze.get("pairwise_gate_model_sha256")
    if not expected_model or sha(pair.MODEL_OUT) != expected_model:
        raise RuntimeError("M1380 frozen model hash mismatch")
    mismatches = []
    for relative, expected in old_freeze["hashes"].items():
        if relative == "mitsake/scrabble_engine/native_bridge.py":
            # M1420 changed this shared bridge after M1380. M1424 freezes the
            # current version and requires complete M1379 root/action parity.
            continue
        if sha(ROOT / relative) != expected:
            mismatches.append(relative)
    if mismatches:
        raise RuntimeError(f"unexpected M1380 frozen input changes: {mismatches}")
    pair.load_teacher()


def root_for(seed: int, block_start: int) -> dict[str, Any]:
    root = teacher.find_root(seed, block_start, pair.OUTCOME_MODEL, pair.LEXICON)
    if root is None:
        raise RuntimeError(f"M1424 root generation failed for seed {seed}")
    return root


def action_key(move: Any) -> str:
    return teacher.move_key(move)


def root_features(root: dict[str, Any], hypothetical_margin: float | None = None) -> np.ndarray:
    view = root["game"].public_view()
    delta = pair.action_vector(view, root["candidate_move"]) - pair.action_vector(view, root["baseline_move"])
    context = pair.context_vector(root)
    if hypothetical_margin is not None:
        context[0] = hypothetical_margin / 300.0
    return (delta[:, None] * context[None, :]).reshape(-1)


def fit_model() -> dict[str, Any]:
    if MODEL.exists():
        raise FileExistsError(MODEL)
    check_inputs()
    result_rows = {int(row["seed"]): row for row in json.loads(
        pair.TRAIN_RESULTS.read_text(encoding="utf-8"))["roots"]}
    lock_rows = {int(row["seed"]): row for row in json.loads(
        pair.TRAIN_ACTIONS.read_text(encoding="utf-8"))["roots"]}
    x_rows: list[np.ndarray] = []
    y_rows: list[float] = []
    root_ids: list[int] = []
    for seed in range(TRAIN_START, TRAIN_START + TRAIN_N):
        root = root_for(seed, TRAIN_START)
        locked = lock_rows[seed]
        if (root["public_root_hash"] != locked["public_root_hash"]
                or action_key(root["baseline_move"]) != locked["baseline_action"]
                or action_key(root["candidate_move"]) != locked["candidate_action"]):
            raise RuntimeError(f"M1379 locked root/action mismatch at {seed}")
        outcome = result_rows[seed]
        actor = int(root["actor"])
        game = root["game"]
        original_margin = int(game.scores[actor] - game.scores[1 - actor])
        baseline_residual = int(outcome["baseline_spread_actor"]) - original_margin
        candidate_residual = int(outcome["candidate_spread_actor"]) - original_margin
        for margin in GRID:
            x_rows.append(root_features(root, float(margin)))
            y_rows.append(mp(margin + candidate_residual) - mp(margin + baseline_residual))
            root_ids.append(seed)
    x = np.asarray(x_rows, dtype=np.float64)
    y = np.asarray(y_rows, dtype=np.float64)
    if x.shape != (TRAIN_N * len(GRID), 90) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise RuntimeError(f"invalid M1424 training matrix shape/values: {x.shape}")
    rms = np.sqrt(np.mean(x * x, axis=0))
    rms[rms < 1e-9] = 1.0
    z = x / rms
    # Divide by the number of original roots so each root's 21 correlated margins
    # contribute total weight one; lambda is fixed before outcomes.
    gram = z.T @ z / TRAIN_N
    rhs = z.T @ y / TRAIN_N
    coefficients = np.linalg.solve(gram + LAMBDA * np.eye(z.shape[1]), rhs)
    pred = z @ coefficients
    model = {"experiment": "M1424", "model": "margin_indexed_pair_delta_ridge_v1",
        "training_roots": TRAIN_N, "synthetic_margin_labels": len(y),
        "margin_grid": list(GRID), "labels_are_correlated_within_root": True,
        "root_total_weight": 1.0, "ridge_lambda": LAMBDA,
        "feature_count": int(x.shape[1]), "training_rmse_descriptive": float(np.sqrt(np.mean((pred-y)**2))),
        "rms": rms.tolist(), "coefficients": coefficients.tolist(),
        "training_results_sha256": sha(pair.TRAIN_RESULTS),
        "training_actions_sha256": sha(pair.TRAIN_ACTIONS),
        "training_features_sha256": sha(pair.TRAIN_PROGRESS),
        "preregistration_sha256": sha(PREREG)}
    MODEL.write_text(json.dumps(model, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in model.items() if k not in ("rms", "coefficients")}, indent=2))
    return model


def score(root: dict[str, Any], model: dict[str, Any]) -> tuple[float, float]:
    start = time.perf_counter_ns()
    features = root_features(root)
    prediction = float((features / np.asarray(model["rms"])) @ np.asarray(model["coefficients"]))
    return prediction, (time.perf_counter_ns() - start) / 1_000_000.0


def lock_roots(start: int, count: int, model: dict[str, Any], block_start: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    roots: list[dict[str, Any]] = []
    locks: list[dict[str, Any]] = []
    for seed in range(start, start + count):
        root = root_for(seed, block_start)
        prediction, model_ms = score(root, model)
        selected = root["candidate_move"] if prediction > 0.0 else root["baseline_move"]
        # The root decision includes the M1373 teacher computation that creates
        # the alternate action; add the M1424 gate scorer on top.
        latency = float(root["decision_ms"]) + model_ms
        row = {"seed": seed, "public_root_hash": root["public_root_hash"],
            "baseline_action": action_key(root["baseline_move"]),
            "candidate_action": action_key(root["candidate_move"]),
            "selected_action": action_key(selected), "prediction": prediction,
            "changed": selected != root["baseline_move"], "decision_ms": latency}
        roots.append(root)
        locks.append(row)
    return roots, locks


def eval_locked(roots: list[dict[str, Any]], locks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for root, lock in zip(roots, locks):
        actor = int(root["actor"])
        baseline_scores, baseline_ms = pair.terminal_scores(root, root["baseline_move"])
        if root["candidate_move"] == root["baseline_move"]:
            candidate_scores, candidate_ms = baseline_scores, baseline_ms
        else:
            candidate_scores, candidate_ms = pair.terminal_scores(root, root["candidate_move"])
        selected_scores, selected_ms = (candidate_scores, candidate_ms) if lock["changed"] else (baseline_scores, baseline_ms)
        baseline_margin = int(baseline_scores[actor] - baseline_scores[1 - actor])
        candidate_margin = int(candidate_scores[actor] - candidate_scores[1 - actor])
        selected_margin = int(selected_scores[actor] - selected_scores[1 - actor])
        rows.append({**lock, "baseline_spread_actor": baseline_margin,
            "candidate_spread_actor": candidate_margin, "selected_spread_actor": selected_margin,
            "baseline_mp_actor": mp(baseline_margin), "candidate_mp_actor": mp(candidate_margin),
            "selected_mp_actor": mp(selected_margin),
            "game_total_ms_baseline": float(root["prefix_chooser_ms"] + root["baseline_root_ms"] + baseline_ms),
            "game_total_ms_candidate": float(root["prefix_chooser_ms"] + lock["decision_ms"] + selected_ms),
        })
    return rows


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, MODEL, PILOT_LOCK, PILOT_RESULT, MAIN_LOCK, PROGRESS, RESULT)):
        raise FileExistsError("M1424 artifacts already exist")
    check_inputs()
    import scrabble_native
    model_path = Path(json.loads(teacher.FIT.read_text(encoding="utf-8"))["models"][teacher.MODEL_NAME]["path"])
    paths = [Path(__file__), PREREG, Path(teacher.__file__), Path(pair.__file__),
        ROOT / "training/m1373_spatial_outcome.py", ROOT / "training/m1243_spatial_value.py",
        pair.SOURCE_FREEZE, pair.MODEL_OUT, pair.TRAIN_PROGRESS, pair.TRAIN_RESULTS,
        pair.TRAIN_ACTIONS, teacher.FIT, model_path,
        ROOT / "mitsake/scrabble_engine/game.py", ROOT / "mitsake/scrabble_engine/moves.py",
        ROOT / "mitsake/scrabble_engine/board.py", ROOT / "mitsake/scrabble_engine/tiles.py",
        ROOT / "mitsake/scrabble_engine/evaluate.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
        ROOT / "mitsake/scrabble_native/src/lib.rs", ROOT / "mitsake/scrabble_native/src/search.rs",
        Path(scrabble_native.__file__), teacher.default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1424", "pilot": [PILOT_START, PILOT_N],
        "main": [MAIN_START, MAIN_N], "smoke": SMOKE_SEED,
        "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                  for p in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    freeze_path = FREEZE_V2 if FREEZE_V2.exists() else FREEZE
    record = json.loads(freeze_path.read_text(encoding="utf-8-sig"))
    if freeze_path == FREEZE_V2 and record.get("parent_freeze_sha256") != sha(FREEZE):
        raise RuntimeError("M1424 v2 source freeze parent mismatch")
    for relative, expected in record["files"].items():
        path = ROOT / relative if not Path(relative).is_absolute() else Path(relative)
        if sha(path) != expected:
            raise RuntimeError(f"M1424 frozen source/input changed: {relative}")


def refreeze_v2() -> None:
    if FREEZE_V2.exists():
        raise FileExistsError(FREEZE_V2)
    original = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    files = original["files"]
    for relative, expected in files.items():
        path = ROOT / relative if not Path(relative).is_absolute() else Path(relative)
        if Path(relative).as_posix() == "mitsake/scripts/m1424_margin_indexed_gate.py":
            continue
        if sha(path) != expected:
            raise RuntimeError(f"M1424 pre-amendment input changed: {relative}")
    updated = {relative: (sha(ROOT / relative) if not Path(relative).is_absolute()
                          else sha(Path(relative))) for relative in files}
    for path in (EXP / "M1424_protocol_amendment_01.md", MODEL, SMOKE, PILOT_LOCK, PILOT_RESULT):
        updated[str(path.relative_to(ROOT))] = sha(path)
    record = {"experiment": "M1424", "amendment": 1,
        "parent_freeze_sha256": sha(FREEZE), "files": updated}
    FREEZE_V2.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def audit_pilot_clock() -> None:
    verify_freeze(); check_inputs()
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    roots, locks = lock_roots(PILOT_START, PILOT_N, model, PILOT_START)
    old = json.loads(PILOT_LOCK.read_text(encoding="utf-8"))
    old_by_seed = {int(row["seed"]): row for row in old["roots"]}
    if len(old_by_seed) != PILOT_N:
        raise RuntimeError("old M1424 pilot lock has duplicate/missing roots")
    for row in locks:
        previous = old_by_seed[int(row["seed"])]
        for key in ("public_root_hash", "baseline_action", "candidate_action", "selected_action", "prediction", "changed"):
            if row[key] != previous[key]:
                raise RuntimeError(f"M1424 pilot changed after timing amendment: seed={row['seed']} field={key}")
    changed = sum(row["changed"] for row in locks)
    latencies = [row["decision_ms"] for row in locks]
    pilot_pass = (changed >= 2 and max(latencies) <= 2050.0
                  and float(np.percentile(latencies, 95)) <= 2000.0)
    PILOT_LOCK_V2.write_text(json.dumps({"experiment": "M1424", "amendment": 1,
        "roots": locks, "parent_action_lock_sha256": sha(PILOT_LOCK),
        "overlap_audit": pair.audit_fresh_roots(roots), "model_sha256": sha(MODEL)},
        indent=2, allow_nan=False) + "\n", encoding="utf-8")
    old_result = json.loads(PILOT_RESULT.read_text(encoding="utf-8"))
    result = {"experiment": "M1424", "stage": "pilot_clock_audit_complete",
        "amendment": 1, "roots": len(roots), "changed": changed,
        "change_rate": changed / len(roots), "decision_p95_ms": float(np.percentile(latencies, 95)),
        "decision_max_ms": max(latencies), "pilot_pass": pilot_pass,
        "pilot_mean_mp_delta_descriptive": old_result["pilot_mean_mp_delta_descriptive"],
        "action_prediction_parity": True, "terminal_outcomes_reused_from_original_pilot": True,
        "actions_sha256": sha(PILOT_LOCK_V2), "source_freeze_sha256": sha(FREEZE_V2)}
    PILOT_RESULT_V2.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def smoke() -> None:
    verify_freeze(); check_inputs()
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    root = root_for(SMOKE_SEED, SMOKE_SEED)
    prediction, model_ms = score(root, model)
    row = {"experiment": "M1424", "stage": "smoke_passed", "seed": SMOKE_SEED,
        "root_hash": root["public_root_hash"], "baseline_action": action_key(root["baseline_move"]),
        "candidate_action": action_key(root["candidate_move"]), "prediction": prediction,
        "model_ms": model_ms, "legal_actions": True,
        "model_sha256": sha(MODEL)}
    SMOKE.write_text(json.dumps(row, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(row, indent=2, allow_nan=False))


def pilot() -> None:
    verify_freeze(); check_inputs()
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    roots, locks = lock_roots(PILOT_START, PILOT_N, model, PILOT_START)
    overlap = pair.audit_fresh_roots(roots)
    PILOT_LOCK.write_text(json.dumps({"experiment": "M1424", "roots": locks,
        "overlap_audit": overlap, "model_sha256": sha(MODEL)}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    latencies = [row["decision_ms"] for row in locks]
    changed = sum(row["changed"] for row in locks)
    pilot_pass = (len(roots) == PILOT_N and changed >= 2 and max(latencies) <= 2050.0
                  and float(np.percentile(latencies, 95)) <= 2000.0)
    if pilot_pass:
        rows = eval_locked(roots, locks)
        delta = [row["selected_mp_actor"] - row["baseline_mp_actor"] for row in rows]
        pilot_mp = float(np.mean(delta))
    else:
        pilot_mp = None
    result = {"experiment": "M1424", "stage": "pilot_complete", "roots": len(roots),
        "changed": changed, "change_rate": changed / len(roots), "decision_p95_ms": float(np.percentile(latencies, 95)),
        "decision_max_ms": max(latencies), "pilot_pass": pilot_pass,
        "pilot_mean_mp_delta_descriptive": pilot_mp, "outcomes_used_for_main_model": False,
        "overlap_audit": overlap, "action_lock_sha256": sha(PILOT_LOCK)}
    PILOT_RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def main_run() -> None:
    verify_freeze(); check_inputs()
    if not PILOT_RESULT_V2.exists() or not json.loads(PILOT_RESULT_V2.read_text(encoding="utf-8"))["pilot_pass"]:
        raise RuntimeError("M1424 pilot gate did not pass")
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    roots, locks = lock_roots(MAIN_START, MAIN_N, model, MAIN_START)
    overlap = pair.audit_fresh_roots(roots)
    if MAIN_LOCK.exists():
        old = json.loads(MAIN_LOCK.read_text(encoding="utf-8"))
        if old["roots"] != locks:
            raise RuntimeError("M1424 main action-lock replay mismatch")
    else:
        MAIN_LOCK.write_text(json.dumps({"experiment": "M1424", "roots": locks,
            "overlap_audit": overlap, "model_sha256": sha(MODEL)}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    old_rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines()
                if line.strip()] if PROGRESS.exists() else []
    done = {int(row["seed"]) for row in old_rows}
    expected_by_seed = {int(row["seed"]): row for row in locks}
    if len(done) != len(old_rows) or not done.issubset(expected_by_seed):
        raise RuntimeError("M1424 progress has duplicate or unexpected seeds")
    for row in old_rows:
        expected = expected_by_seed[int(row["seed"])]
        for key in ("public_root_hash", "baseline_action", "candidate_action", "selected_action", "prediction", "changed"):
            if row.get(key) != expected.get(key):
                raise RuntimeError(f"M1424 durable progress/action-lock mismatch at seed {row['seed']}: {key}")
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for root, lock in zip(roots, locks):
            seed = int(lock["seed"])
            if seed in done:
                continue
            row = eval_locked([root], [lock])[0]
            out.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")
            out.flush(); old_rows.append(row)
            if len(old_rows) % 50 == 0:
                print(json.dumps({"completed": len(old_rows), "changed": sum(r["changed"] for r in old_rows)}), flush=True)
    ordered = sorted(old_rows, key=lambda row: int(row["seed"]))
    if len(ordered) != MAIN_N:
        raise RuntimeError(f"incomplete M1424 main: {len(ordered)}/{MAIN_N}")
    delta = np.asarray([r["selected_mp_actor"] - r["baseline_mp_actor"] for r in ordered], dtype=np.float64)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.empty(20_000, dtype=np.float64)
    for first in range(0, len(boot), 256):
        last = min(first + 256, len(boot))
        samples = rng.integers(0, MAIN_N, size=(last - first, MAIN_N))
        boot[first:last] = np.mean(delta[samples], axis=1)
    lower, upper = np.percentile(boot, [2.5, 97.5])
    changed = sum(bool(r["changed"]) for r in ordered)
    result = {"experiment": "M1424", "stage": "main_complete", "roots": len(ordered),
        "changed": changed, "change_rate": changed / MAIN_N,
        "mean_mp_delta": float(np.mean(delta)), "mp_ci95": [float(lower), float(upper)],
        "baseline_wdl": {"wins": sum(r["baseline_mp_actor"] == 1 for r in ordered),
                         "draws": sum(r["baseline_mp_actor"] == .5 for r in ordered),
                         "losses": sum(r["baseline_mp_actor"] == 0 for r in ordered)},
        "selected_wdl": {"wins": sum(r["selected_mp_actor"] == 1 for r in ordered),
                         "draws": sum(r["selected_mp_actor"] == .5 for r in ordered),
                         "losses": sum(r["selected_mp_actor"] == 0 for r in ordered)},
        "mean_spread_delta": float(np.mean([r["selected_spread_actor"] - r["baseline_spread_actor"] for r in ordered])),
        "decision_p95_ms": float(np.percentile([r["decision_ms"] for r in ordered], 95)),
        "decision_max_ms": float(max(r["decision_ms"] for r in ordered)),
        "mean_game_total_ms_baseline": float(np.mean([r["game_total_ms_baseline"] for r in ordered])),
        "mean_game_total_ms_selected": float(np.mean([r["game_total_ms_candidate"] for r in ordered])),
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_replicates": len(boot),
        "overlap_audit": overlap, "advance_to_serious_opponent_registration": bool(
            changed / MAIN_N >= .05 and np.mean(delta) >= .02 and lower > 0),
        "main_actions_sha256": sha(MAIN_LOCK), "progress_sha256": sha(PROGRESS),
        "model_sha256": sha(MODEL), "source_freeze_sha256": sha(FREEZE_V2)}
    if RESULT.exists():
        raise FileExistsError(RESULT)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("freeze", "refreeze-v2", "fit", "smoke", "pilot", "pilot-clock-audit", "run"))
    stage = parser.parse_args().stage
    if stage == "freeze":
        freeze()
    elif stage == "refreeze-v2":
        refreeze_v2()
    elif stage == "fit":
        verify_freeze(); fit_model()
    elif stage == "smoke":
        smoke()
    elif stage == "pilot":
        pilot()
    elif stage == "pilot-clock-audit":
        audit_pilot_clock()
    else:
        main_run()
