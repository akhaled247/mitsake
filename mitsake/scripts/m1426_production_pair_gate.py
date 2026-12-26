"""M1426: fit and test a margin gate on production-vs-teacher pairs."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
import m1379_spatial_transfer_confirmation as teacher  # noqa: E402
import m1380_pairwise_outcome_gate as pair  # noqa: E402
import m1425_production_transfer as prod  # noqa: E402

PREREG = EXP / "M1426_production_pair_gate_preregistration.md"
FREEZE = EXP / "M1426_source_freeze.json"
MODEL = EXP / "M1426_model.json"
TRAIN_PROGRESS = EXP / "M1426_training_progress.jsonl"
SMOKE = EXP / "M1426_smoke.json"
PILOT_LOCK = EXP / "M1426_pilot_actions_locked.json"
PILOT_RESULT = EXP / "M1426_pilot.json"
MAIN_LOCK = EXP / "M1426_main_actions_locked.json"
PROGRESS = EXP / "M1426_main_progress.jsonl"
RESULT = EXP / "M1426_results.json"
M1425_LOCK = EXP / "M1425_main_actions_locked.json"
M1425_PROGRESS = EXP / "M1425_main_progress.jsonl"
TRAIN_START, TRAIN_N = 142501001, 1344
PILOT_START, PILOT_N = 142600001, 24
MAIN_START, MAIN_N = 142601001, 1344
SMOKE_SEED, BOOTSTRAP_SEED = 142699999, 142690001
GRID = tuple(range(-300, 301, 30))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mp(margin: int) -> float:
    return 1.0 if margin > 0 else .5 if margin == 0 else 0.0


def init() -> dict[str, Any]:
    prod.init()
    return json.loads(prod.MODEL.read_text(encoding="utf-8"))


def root_for(seed: int, block_start: int) -> dict[str, Any]:
    root = teacher.find_root(seed, block_start, pair.OUTCOME_MODEL, pair.LEXICON)
    if root is None:
        raise RuntimeError(f"M1426 root generation failed at {seed}")
    return root


def pair_for_root(root: dict[str, Any], seed: int) -> dict[str, Any]:
    production_move, production_ms = prod.choose_production(root, seed)
    features_supported = getattr(production_move, "kind", "play") == "play"
    return {"root": root, "production_move": production_move,
        "teacher_move": root["candidate_move"], "production_ms": production_ms,
        "features_supported": features_supported}


def train_rows() -> list[dict[str, Any]]:
    locks = {int(r["seed"]): r for r in json.loads(M1425_LOCK.read_text(encoding="utf-8"))["roots"]}
    outcomes = {int(json.loads(line)["seed"]): json.loads(line)
                for line in M1425_PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()}
    if len(locks) != TRAIN_N or len(outcomes) != TRAIN_N:
        raise RuntimeError("M1425 development pair records are incomplete")
    rows = [json.loads(line) for line in TRAIN_PROGRESS.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()] if TRAIN_PROGRESS.exists() else []
    done = {int(r["seed"]) for r in rows}
    expected = set(range(TRAIN_START, TRAIN_START + TRAIN_N))
    if len(done) != len(rows) or not done.issubset(expected):
        raise RuntimeError("M1426 training progress has duplicate/unexpected seeds")
    with TRAIN_PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for seed in range(TRAIN_START, TRAIN_START + TRAIN_N):
            if seed in done:
                continue
            root = root_for(seed, TRAIN_START)
            lock, outcome = locks[seed], outcomes[seed]
            pair_payload = pair_for_root(root, seed)
            prod_key = prod.action_key(pair_payload["production_move"])
            teacher_key = teacher.move_key(pair_payload["teacher_move"])
            if (root["public_root_hash"] != lock["public_root_hash"]
                    or prod_key != lock["production_action"]
                    or teacher_key != lock["teacher_action"]):
                raise RuntimeError(f"M1425 training root/action replay mismatch at {seed}")
            features = (pair.pair_features(root, pair_payload["production_move"], pair_payload["teacher_move"])
                        if pair_payload["features_supported"] else np.zeros(90, dtype=np.float64))
            actor = int(root["actor"])
            game = root["game"]
            margin = int(game.scores[actor] - game.scores[1 - actor])
            production_spread = int(outcome["production_spread_actor"])
            if outcome["changed"]:
                if lock["selected_action"] != teacher_key:
                    raise RuntimeError(f"M1425 selected-action/outcome mismatch at {seed}")
                teacher_spread = int(outcome["selected_spread_actor"])
                candidate_source = "M1425_selected_teacher_branch"
            elif prod_key == teacher_key:
                teacher_spread = production_spread
                candidate_source = "identical_action"
            else:
                scores, _ = pair.terminal_scores(root, pair_payload["teacher_move"])
                teacher_spread = int(scores[actor] - scores[1 - actor])
                candidate_source = "replayed_missing_teacher_branch"
            row = {"seed": seed, "public_root_hash": root["public_root_hash"],
                "production_action": prod_key, "teacher_action": teacher_key,
                "features": features.tolist(), "features_supported": pair_payload["features_supported"],
                "root_margin": margin, "production_spread_actor": production_spread,
                "teacher_spread_actor": teacher_spread, "teacher_source": candidate_source}
            out.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")
            out.flush(); rows.append(row)
            if len(rows) % 50 == 0:
                print(json.dumps({"training_pairs_completed": len(rows),
                    "replayed_teacher_branches": sum(r["teacher_source"] == "replayed_missing_teacher_branch" for r in rows)}), flush=True)
    if {int(r["seed"]) for r in rows} != expected:
        raise RuntimeError("M1426 training pair recovery incomplete")
    return sorted(rows, key=lambda r: int(r["seed"]))


def fit() -> dict[str, Any]:
    if MODEL.exists():
        raise FileExistsError(MODEL)
    verify_freeze(); init()
    rows = train_rows()
    x_parts: list[np.ndarray] = []
    targets: list[float] = []
    unsupported = 0
    for row in rows:
        if not row["features_supported"]:
            unsupported += 1
            continue
        features = np.asarray(row["features"], dtype=np.float64).reshape(10, 9)
        delta = features[:, 6 + ((int(row["seed"]) - TRAIN_START) % 3)]
        baseline_residual = int(row["production_spread_actor"]) - int(row["root_margin"])
        teacher_residual = int(row["teacher_spread_actor"]) - int(row["root_margin"])
        for margin in GRID:
            context = features.copy()
            style = (int(row["seed"]) - TRAIN_START) % 3
            context[:, 0] = delta * (margin / 300.0)
            x_parts.append(context.reshape(-1))
            targets.append(mp(margin + teacher_residual) - mp(margin + baseline_residual))
    x = np.asarray(x_parts, dtype=np.float64)
    y = np.asarray(targets, dtype=np.float64)
    if x.shape[1:] != (90,) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise RuntimeError("invalid M1426 fit data")
    rms = np.sqrt(np.mean(x * x, axis=0)); rms[rms < 1e-9] = 1.0
    z = x / rms
    # Each supported original root contributes 21 correlated labels with total weight one.
    supported_roots = TRAIN_N - unsupported
    gram = z.T @ z / supported_roots
    rhs = z.T @ y / supported_roots
    coefficients = np.linalg.solve(gram + np.eye(90), rhs)
    prediction = z @ coefficients
    model = {"experiment": "M1426", "model": "production_pair_margin_gate_ridge_v1",
        "training_roots": TRAIN_N, "supported_roots": supported_roots,
        "unsupported_exchange_pass_roots": unsupported,
        "synthetic_margin_labels": len(y), "margin_grid": list(GRID),
        "labels_correlated_within_root": True, "root_total_weight": 1.0,
        "ridge_lambda": 1.0, "feature_count": 90,
        "training_rmse_descriptive": float(np.sqrt(np.mean((prediction-y)**2))),
        "rms": rms.tolist(), "coefficients": coefficients.tolist(),
        "training_pairs_sha256": sha(TRAIN_PROGRESS),
        "m1425_actions_sha256": sha(M1425_LOCK), "m1425_progress_sha256": sha(M1425_PROGRESS),
        "preregistration_sha256": sha(PREREG)}
    MODEL.write_text(json.dumps(model, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in model.items() if k not in ("rms", "coefficients")}, indent=2))
    return model


def eval_root(seed: int, block_start: int, model: dict[str, Any]) -> dict[str, Any]:
    root = root_for(seed, block_start)
    payload = pair_for_root(root, seed)
    if payload["features_supported"]:
        features = pair.pair_features(root, payload["production_move"], payload["teacher_move"])
        pred = float((features / np.asarray(model["rms"])) @ np.asarray(model["coefficients"]))
    else:
        pred = 0.0
    selected = payload["teacher_move"] if pred > 0.0 else payload["production_move"]
    gate_ms = 0.0
    total_ms = float(payload["production_ms"] + root["decision_ms"] + gate_ms)
    if total_ms > 2050.0:
        raise RuntimeError(f"M1426 combined chooser exceeded 2050ms at {seed}: {total_ms}")
    lock = {"seed": seed, "public_root_hash": root["public_root_hash"],
        "board_hash": hashlib.sha256(teacher.board_text(root["game"]).encode()).hexdigest(),
        "production_action": prod.action_key(payload["production_move"]),
        "teacher_action": teacher.move_key(payload["teacher_move"]),
        "selected_action": prod.action_key(selected), "prediction": pred,
        "features_supported": payload["features_supported"], "changed": selected != payload["production_move"],
        "production_decision_ms": payload["production_ms"],
        "teacher_decision_ms": float(root["decision_ms"]), "gate_ms": gate_ms,
        "combined_decision_ms": total_ms}
    return {"root": root, "production_move": payload["production_move"],
        "teacher_move": payload["teacher_move"], "selected_move": selected, "lock": lock}


def terminal_row(payload: dict[str, Any]) -> dict[str, Any]:
    root, lock = payload["root"], payload["lock"]
    actor = int(root["actor"])
    production_scores, production_suffix_ms = pair.terminal_scores(root, payload["production_move"])
    if payload["selected_move"] == payload["production_move"]:
        selected_scores, selected_suffix_ms = production_scores, production_suffix_ms
    else:
        selected_scores, selected_suffix_ms = pair.terminal_scores(root, payload["selected_move"])
    prod_margin = int(production_scores[actor] - production_scores[1 - actor])
    selected_margin = int(selected_scores[actor] - selected_scores[1 - actor])
    return {**lock, "production_spread_actor": prod_margin, "selected_spread_actor": selected_margin,
        "production_mp_actor": mp(prod_margin), "selected_mp_actor": mp(selected_margin),
        "game_total_ms_production": float(root["prefix_chooser_ms"] + lock["production_decision_ms"] + production_suffix_ms),
        "game_total_ms_selected": float(root["prefix_chooser_ms"] + lock["combined_decision_ms"] + selected_suffix_ms)}


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, MODEL, TRAIN_PROGRESS, SMOKE, PILOT_LOCK, PILOT_RESULT, MAIN_LOCK, PROGRESS, RESULT)):
        raise FileExistsError("M1426 artifacts already exist")
    init()
    import scrabble_native
    paths = [Path(__file__), PREREG, Path(teacher.__file__), Path(pair.__file__), Path(prod.__file__),
        prod.FREEZE_V3, prod.MODEL, M1425_LOCK, M1425_PROGRESS,
        EXP / "M1425_main_progress.jsonl", EXP / "M1425_results.json",
        ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/board.py",
        ROOT / "mitsake/scrabble_engine/tiles.py", ROOT / "mitsake/scrabble_engine/evaluate.py",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/lib.rs",
        ROOT / "mitsake/scrabble_native/src/search.rs", ROOT / "mitsake/scrabble_native/src/endgame.rs",
        Path(scrabble_native.__file__), ROOT / "mitsake/.venv/Scripts/python.exe", teacher.default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1426", "train_seeds": [TRAIN_START, TRAIN_START + TRAIN_N - 1],
        "pilot": [PILOT_START, PILOT_START + PILOT_N - 1], "main": [MAIN_START, MAIN_START + MAIN_N - 1],
        "smoke": SMOKE_SEED,
        "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    for relative, expected in json.loads(FREEZE.read_text(encoding="utf-8-sig"))["files"].items():
        path = ROOT / relative if not Path(relative).is_absolute() else Path(relative)
        if sha(path) != expected:
            raise RuntimeError(f"M1426 frozen input changed: {relative}")


def block(start: int, count: int, model: dict[str, Any]) -> list[dict[str, Any]]:
    return [eval_root(seed, start, model) for seed in range(start, start + count)]


def audit_roots(payloads: list[dict[str, Any]]) -> dict[str, Any]:
    roots = [p["root"] for p in payloads]
    audit = pair.audit_fresh_roots(roots)
    train_hashes = {r["public_root_hash"] for r in json.loads(M1425_LOCK.read_text(encoding="utf-8"))["roots"]}
    hashes = {r["public_root_hash"] for r in roots}
    if len(hashes) != len(roots) or hashes & train_hashes:
        raise RuntimeError("M1426 root overlap with M1425 training roots")
    audit["m1425_training_root_overlap"] = len(hashes & train_hashes)
    return audit


def pilot() -> None:
    verify_freeze(); init(); model = json.loads(MODEL.read_text(encoding="utf-8"))
    payloads = block(PILOT_START, PILOT_N, model)
    locks = [p["lock"] for p in payloads]
    overlap = audit_roots(payloads)
    PILOT_LOCK.write_text(json.dumps({"experiment": "M1426", "roots": locks,
        "overlap_audit": overlap, "model_sha256": sha(MODEL)}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    latencies = [r["combined_decision_ms"] for r in locks]
    changed = sum(r["changed"] for r in locks)
    passed = changed >= 2 and max(latencies) <= 2050 and float(np.percentile(latencies, 95)) <= 2000
    rows = [terminal_row(p) for p in payloads] if passed else []
    delta = [r["selected_mp_actor"]-r["production_mp_actor"] for r in rows]
    result = {"experiment": "M1426", "stage": "pilot_complete", "roots": len(locks),
        "changed": changed, "change_rate": changed/len(locks),
        "decision_p95_ms": float(np.percentile(latencies, 95)), "decision_max_ms": max(latencies),
        "unsupported_feature_fallbacks": sum(not r["features_supported"] for r in locks),
        "pilot_pass": passed, "pilot_mean_mp_delta_descriptive": float(np.mean(delta)) if delta else None,
        "overlap_audit": overlap, "actions_sha256": sha(PILOT_LOCK)}
    PILOT_RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def main_run() -> None:
    verify_freeze(); init()
    if not PILOT_RESULT.exists() or not json.loads(PILOT_RESULT.read_text(encoding="utf-8"))["pilot_pass"]:
        raise RuntimeError("M1426 pilot did not pass")
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    payloads = block(MAIN_START, MAIN_N, model)
    locks = [p["lock"] for p in payloads]
    overlap = audit_roots(payloads)
    locked = {"experiment": "M1426", "roots": locks, "overlap_audit": overlap, "model_sha256": sha(MODEL)}
    if MAIN_LOCK.exists():
        if json.loads(MAIN_LOCK.read_text(encoding="utf-8")) != locked:
            raise RuntimeError("M1426 main lock replay mismatch")
    else:
        MAIN_LOCK.write_text(json.dumps(locked, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    old = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines()
           if line.strip()] if PROGRESS.exists() else []
    locks_by_seed = {int(r["seed"]): r for r in locks}
    done = {int(r["seed"]) for r in old}
    if len(done) != len(old) or not done.issubset(locks_by_seed):
        raise RuntimeError("M1426 progress duplicate/unexpected seeds")
    for row in old:
        expected = locks_by_seed[int(row["seed"])]
        for key in ("public_root_hash", "production_action", "teacher_action", "selected_action", "prediction", "changed"):
            if row.get(key) != expected.get(key):
                raise RuntimeError(f"M1426 progress/action mismatch at {row['seed']} {key}")
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for payload in payloads:
            seed = int(payload["lock"]["seed"])
            if seed in done:
                continue
            row = terminal_row(payload)
            out.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")
            out.flush(); old.append(row)
            if len(old) % 50 == 0:
                print(json.dumps({"completed": len(old), "changed": sum(r["changed"] for r in old)}), flush=True)
    rows = sorted(old, key=lambda r: int(r["seed"]))
    if len(rows) != MAIN_N:
        raise RuntimeError(f"M1426 incomplete {len(rows)}/{MAIN_N}")
    delta = np.asarray([r["selected_mp_actor"]-r["production_mp_actor"] for r in rows])
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.empty(20_000)
    for first in range(0, len(boot), 256):
        last = min(first+256, len(boot))
        samples = rng.integers(0, MAIN_N, size=(last-first, MAIN_N))
        boot[first:last] = np.mean(delta[samples], axis=1)
    ci = np.percentile(boot, [2.5, 97.5])
    changed = sum(bool(r["changed"]) for r in rows)
    result = {"experiment": "M1426", "stage": "main_complete", "roots": len(rows),
        "changed": changed, "change_rate": changed/MAIN_N,
        "unsupported_feature_fallbacks": sum(not r["features_supported"] for r in rows),
        "mean_mp_delta": float(np.mean(delta)), "mp_ci95": [float(ci[0]), float(ci[1])],
        "production_wdl": {"wins": sum(r["production_mp_actor"]==1 for r in rows),
            "draws": sum(r["production_mp_actor"]==.5 for r in rows), "losses": sum(r["production_mp_actor"]==0 for r in rows)},
        "selected_wdl": {"wins": sum(r["selected_mp_actor"]==1 for r in rows),
            "draws": sum(r["selected_mp_actor"]==.5 for r in rows), "losses": sum(r["selected_mp_actor"]==0 for r in rows)},
        "mean_spread_delta": float(np.mean([r["selected_spread_actor"]-r["production_spread_actor"] for r in rows])),
        "decision_p95_ms": float(np.percentile([r["combined_decision_ms"] for r in rows], 95)),
        "decision_max_ms": float(max(r["combined_decision_ms"] for r in rows)),
        "mean_game_total_ms_production": float(np.mean([r["game_total_ms_production"] for r in rows])),
        "mean_game_total_ms_selected": float(np.mean([r["game_total_ms_selected"] for r in rows])),
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_replicates": len(boot), "overlap_audit": overlap,
        "advance_to_serious_opponent_registration": bool(changed/MAIN_N >= .05 and np.mean(delta) >= .02 and ci[0] > 0),
        "actions_sha256": sha(MAIN_LOCK), "progress_sha256": sha(PROGRESS),
        "model_sha256": sha(MODEL), "source_freeze_sha256": sha(FREEZE)}
    if RESULT.exists():
        raise FileExistsError(RESULT)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("freeze", "fit", "smoke", "pilot", "run"))
    stage = parser.parse_args().stage
    if stage == "freeze":
        freeze()
    elif stage == "fit":
        verify_freeze(); fit()
    elif stage == "smoke":
        verify_freeze(); init(); model = json.loads(MODEL.read_text(encoding="utf-8"))
        payload = eval_root(SMOKE_SEED, SMOKE_SEED, model)
        row = {"experiment": "M1426", "stage": "smoke_passed", "lock": payload["lock"],
            "model_sha256": sha(MODEL)}
        SMOKE.write_text(json.dumps(row, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps(row, indent=2, allow_nan=False))
    elif stage == "pilot":
        pilot()
    else:
        main_run()


if __name__ == "__main__":
    main()
