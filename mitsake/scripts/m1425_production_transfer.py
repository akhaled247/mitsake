"""M1425: evaluate M1424 margin gate on production SearchAgent action pairs."""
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
import m1424_margin_indexed_gate as margin_gate  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402

PREREG = EXP / "M1425_production_transfer_preregistration.md"
FREEZE = EXP / "M1425_source_freeze.json"
FREEZE_V2 = EXP / "M1425_source_freeze_v2.json"
FREEZE_V3 = EXP / "M1425_source_freeze_v3.json"
MODEL = EXP / "M1424_model.json"
SMOKE = EXP / "M1425_smoke.json"
PILOT_LOCK = EXP / "M1425_pilot_actions_locked.json"
PILOT_RESULT = EXP / "M1425_pilot.json"
MAIN_LOCK = EXP / "M1425_main_actions_locked.json"
PROGRESS = EXP / "M1425_main_progress.jsonl"
RESULT = EXP / "M1425_results.json"
PILOT_START, PILOT_N = 142500001, 24
MAIN_START, MAIN_N = 142501001, 1344
SMOKE_SEED, BOOTSTRAP_SEED = 142599999, 142590001
DECISION_MS = 2000.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mp(margin: int) -> float:
    return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0


def action_key(move: Any) -> str:
    kind = getattr(move, "kind", "play")
    if kind == "play":
        return teacher.move_key(move)
    if kind == "exchange":
        return json.dumps({"exchange": list(move.exchange)}, separators=(",", ":"))
    if kind == "pass":
        return "pass"
    raise RuntimeError(f"unknown move kind {kind!r}")


def init() -> dict[str, Any]:
    margin_gate.verify_freeze()
    margin_gate.check_inputs()
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    return model


def choose_production(root: dict[str, Any], seed: int) -> tuple[Any, float]:
    agent = SearchAgent(seed=seed ^ 0x4D31343235, candidates=6, trials=4,
        rollout_depth=1, exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=DECISION_MS, search_decision_deadline_reserve_ms=20.0,
        candidate_pool="equity", reject_score_sacrifice_override=False)
    started = time.perf_counter()
    move = agent.choose(root["game"].public_view(root["actor"]))
    elapsed = (time.perf_counter() - started) * 1000.0
    if elapsed > DECISION_MS + 50.0:
        raise RuntimeError(f"production chooser exceeded cap at seed {seed}: {elapsed:.2f}ms")
    if move is None:
        raise RuntimeError(f"production chooser returned no move at seed {seed}")
    return move, elapsed


def eval_root(seed: int, block_start: int, model: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    root = teacher.find_root(seed, block_start, pair.OUTCOME_MODEL, pair.LEXICON)
    if root is None:
        raise RuntimeError(f"M1425 root generation failed at seed {seed}")
    prod_move, prod_ms = choose_production(root, seed)
    supported = getattr(prod_move, "kind", "play") == "play"
    gate_start = time.perf_counter_ns()
    if supported:
        features = pair.pair_features(root, prod_move, root["candidate_move"])
        prediction = float((features / np.asarray(model["rms"])) @ np.asarray(model["coefficients"]))
    else:
        # The frozen training model contains placement features only.
        prediction = 0.0
    gate_ms = (time.perf_counter_ns() - gate_start) / 1_000_000.0
    selected = root["candidate_move"] if prediction > 0.0 else prod_move
    total_candidate_ms = prod_ms + float(root["decision_ms"]) + gate_ms
    if total_candidate_ms > DECISION_MS + 50.0:
        raise RuntimeError(f"combined production/teacher gate exceeded cap at seed {seed}: {total_candidate_ms:.2f}ms")
    lock = {"seed": seed, "public_root_hash": root["public_root_hash"],
        "board_hash": hashlib.sha256(teacher.board_text(root["game"]).encode()).hexdigest(),
        "production_action": action_key(prod_move),
        "teacher_action": teacher.move_key(root["candidate_move"]),
        "selected_action": action_key(selected), "prediction": prediction,
        "pair_features_supported": supported, "changed": selected != prod_move, "production_decision_ms": prod_ms,
        "teacher_decision_ms": float(root["decision_ms"]), "gate_ms": gate_ms,
        "candidate_decision_ms": total_candidate_ms}
    payload = {"root": root, "production_move": prod_move, "selected_move": selected,
               "lock": lock}
    return payload, lock


def terminal_row(payload: dict[str, Any]) -> dict[str, Any]:
    root, prod_move, selected = payload["root"], payload["production_move"], payload["selected_move"]
    lock = payload["lock"]
    actor = int(root["actor"])
    prod_scores, prod_suffix_ms = pair.terminal_scores(root, prod_move)
    if selected == prod_move:
        chosen_scores, chosen_suffix_ms = prod_scores, prod_suffix_ms
    else:
        chosen_scores, chosen_suffix_ms = pair.terminal_scores(root, selected)
    prod_margin = int(prod_scores[actor] - prod_scores[1 - actor])
    selected_margin = int(chosen_scores[actor] - chosen_scores[1 - actor])
    return {**lock, "production_spread_actor": prod_margin,
        "selected_spread_actor": selected_margin,
        "production_mp_actor": mp(prod_margin), "selected_mp_actor": mp(selected_margin),
        "game_total_ms_production": float(root["prefix_chooser_ms"] + lock["production_decision_ms"] + prod_suffix_ms),
        "game_total_ms_selected": float(root["prefix_chooser_ms"] + lock["candidate_decision_ms"] + chosen_suffix_ms)}


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, PILOT_LOCK, PILOT_RESULT, MAIN_LOCK, PROGRESS, RESULT)):
        raise FileExistsError("M1425 artifacts already exist")
    model = init()
    import scrabble_native
    paths = [Path(__file__), PREREG, Path(teacher.__file__), Path(pair.__file__),
        Path(margin_gate.__file__), MODEL, EXP / "M1424_source_freeze_v2.json",
        ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/board.py",
        ROOT / "mitsake/scrabble_engine/tiles.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
        ROOT / "mitsake/scrabble_native/src/lib.rs", ROOT / "mitsake/scrabble_native/src/search.rs",
        ROOT / "mitsake/scrabble_native/src/endgame.rs", Path(scrabble_native.__file__),
        EXP / "M1379_results_actions_locked.json", EXP / "M1379_results_progress.jsonl",
        EXP / "M1380_training_rows.jsonl", teacher.default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1425", "pilot": [PILOT_START, PILOT_N],
        "main": [MAIN_START, MAIN_N], "smoke": SMOKE_SEED,
        "model_sha256": sha(MODEL), "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                  for p in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    path = FREEZE_V3 if FREEZE_V3.exists() else FREEZE_V2 if FREEZE_V2.exists() else FREEZE
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if path == FREEZE_V2 and record.get("parent_freeze_sha256") != sha(FREEZE):
        raise RuntimeError("M1425 v2 source freeze parent mismatch")
    if path == FREEZE_V3 and record.get("parent_freeze_sha256") != sha(FREEZE_V2):
        raise RuntimeError("M1425 v3 source freeze parent mismatch")
    if record["model_sha256"] != sha(MODEL):
        raise RuntimeError("M1425 model hash changed")
    for relative, expected in record["files"].items():
        path = ROOT / relative if not Path(relative).is_absolute() else Path(relative)
        if sha(path) != expected:
            raise RuntimeError(f"M1425 frozen input changed: {relative}")


def refreeze_v3() -> None:
    if FREEZE_V3.exists():
        raise FileExistsError(FREEZE_V3)
    prior = json.loads(FREEZE_V2.read_text(encoding="utf-8-sig"))
    files: dict[str, str] = {}
    for relative, expected in prior["files"].items():
        normalized = Path(relative).as_posix()
        if normalized in (
            "mitsake/scripts/m1425_production_transfer.py",
            "ai-vault-scrabble/AI_Vault/experiments/M1425_production_transfer_preregistration.md",
        ):
            continue
        path = Path(relative) if Path(relative).is_absolute() else ROOT / relative
        if sha(path) != expected:
            raise RuntimeError(f"M1425 v2 frozen input mismatch: {relative}")
        key = str(path) if path.is_absolute() and not path.is_relative_to(ROOT) else str(path.relative_to(ROOT))
        files[key] = expected
    for path in (Path(__file__), PREREG, EXP / "M1425_protocol_amendment_02.md"):
        files[str(path.relative_to(ROOT))] = sha(path)
    record = {"experiment": "M1425", "amendment": 2,
        "parent_freeze_sha256": sha(FREEZE_V2), "model_sha256": sha(MODEL), "files": files}
    FREEZE_V3.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def refreeze_v2() -> None:
    if FREEZE_V2.exists():
        raise FileExistsError(FREEZE_V2)
    original = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in original["files"].items():
        path = ROOT / relative if not Path(relative).is_absolute() else Path(relative)
        if Path(relative).as_posix() in (
            "mitsake/scripts/m1425_production_transfer.py",
            "ai-vault-scrabble/AI_Vault/experiments/M1425_production_transfer_preregistration.md",
        ):
            continue
        if sha(path) != expected:
            raise RuntimeError(f"M1425 pre-amendment input changed: {relative}")
    import scrabble_native
    updated = dict(original["files"])
    for relative in (
        "mitsake/scripts/m1425_production_transfer.py",
        "ai-vault-scrabble/AI_Vault/experiments/M1425_production_transfer_preregistration.md",
    ):
        updated[relative] = sha(ROOT / relative)
    extra = [Path(scrabble_native.__file__), ROOT / "mitsake/.venv/Scripts/python.exe",
             EXP / "M1425_protocol_amendment_01.md", SMOKE]
    for path in extra:
        updated[str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)] = sha(path)
    FREEZE_V2.write_text(json.dumps({"experiment": "M1425", "amendment": 1,
        "parent_freeze_sha256": sha(FREEZE), "files": updated}, indent=2) + "\n", encoding="utf-8")


def lock_block(start: int, count: int, model: dict[str, Any]) -> list[dict[str, Any]]:
    return [eval_root(seed, start, model)[0] for seed in range(start, start + count)]


def roots_from_payloads(payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [payload["root"] for payload in payloads]


def pilot() -> None:
    verify_freeze(); model = init()
    payloads = lock_block(PILOT_START, PILOT_N, model)
    locks = [payload["lock"] for payload in payloads]
    overlap = pair.audit_fresh_roots(roots_from_payloads(payloads))
    PILOT_LOCK.write_text(json.dumps({"experiment": "M1425", "roots": locks,
        "overlap_audit": overlap, "model_sha256": sha(MODEL)}, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    latencies = [row["candidate_decision_ms"] for row in locks]
    changed = sum(row["changed"] for row in locks)
    passed = len(locks) == PILOT_N and changed >= 2 and max(latencies) <= 2050.0 and float(np.percentile(latencies, 95)) <= 2000.0
    rows = [terminal_row(payload) for payload in payloads] if passed else []
    delta = [row["selected_mp_actor"] - row["production_mp_actor"] for row in rows]
    result = {"experiment": "M1425", "stage": "pilot_complete", "roots": len(locks),
        "changed": changed, "change_rate": changed / len(locks),
        "decision_p95_ms": float(np.percentile(latencies, 95)), "decision_max_ms": max(latencies),
        "pilot_pass": passed, "pilot_mean_mp_delta_descriptive": float(np.mean(delta)) if delta else None,
        "overlap_audit": overlap, "action_lock_sha256": sha(PILOT_LOCK)}
    PILOT_RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def main_run() -> None:
    verify_freeze(); model = init()
    if not PILOT_RESULT.exists() or not json.loads(PILOT_RESULT.read_text(encoding="utf-8"))["pilot_pass"]:
        raise RuntimeError("M1425 pilot did not pass")
    payloads = lock_block(MAIN_START, MAIN_N, model)
    locks = [payload["lock"] for payload in payloads]
    overlap = pair.audit_fresh_roots(roots_from_payloads(payloads))
    lock_data = {"experiment": "M1425", "roots": locks, "overlap_audit": overlap,
                 "model_sha256": sha(MODEL)}
    if MAIN_LOCK.exists():
        if json.loads(MAIN_LOCK.read_text(encoding="utf-8")) != lock_data:
            raise RuntimeError("M1425 main action lock replay mismatch")
    else:
        MAIN_LOCK.write_text(json.dumps(lock_data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    old = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines()
           if line.strip()] if PROGRESS.exists() else []
    by_seed = {int(row["seed"]): row for row in locks}
    done = {int(row["seed"]) for row in old}
    if len(done) != len(old) or not done.issubset(by_seed):
        raise RuntimeError("M1425 progress seed corruption")
    for row in old:
        expected = by_seed[int(row["seed"])]
        for key in ("public_root_hash", "production_action", "teacher_action", "selected_action", "prediction", "changed"):
            if row.get(key) != expected.get(key):
                raise RuntimeError(f"M1425 progress/action mismatch at {row['seed']} {key}")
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
    rows = sorted(old, key=lambda row: int(row["seed"]))
    if len(rows) != MAIN_N:
        raise RuntimeError(f"incomplete M1425 screen {len(rows)}/{MAIN_N}")
    delta = np.asarray([r["selected_mp_actor"] - r["production_mp_actor"] for r in rows])
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.empty(20_000)
    for first in range(0, len(boot), 256):
        last = min(first + 256, len(boot))
        samples = rng.integers(0, MAIN_N, size=(last-first, MAIN_N))
        boot[first:last] = np.mean(delta[samples], axis=1)
    ci = np.percentile(boot, [2.5, 97.5])
    changed = sum(bool(r["changed"]) for r in rows)
    result = {"experiment": "M1425", "stage": "main_complete", "roots": MAIN_N,
        "changed": changed, "change_rate": changed / MAIN_N,
        "mean_mp_delta": float(np.mean(delta)), "mp_ci95": [float(ci[0]), float(ci[1])],
        "production_wdl": {"wins": sum(r["production_mp_actor"] == 1 for r in rows),
            "draws": sum(r["production_mp_actor"] == .5 for r in rows),
            "losses": sum(r["production_mp_actor"] == 0 for r in rows)},
        "selected_wdl": {"wins": sum(r["selected_mp_actor"] == 1 for r in rows),
            "draws": sum(r["selected_mp_actor"] == .5 for r in rows),
            "losses": sum(r["selected_mp_actor"] == 0 for r in rows)},
        "mean_spread_delta": float(np.mean([r["selected_spread_actor"]-r["production_spread_actor"] for r in rows])),
        "decision_p95_ms": float(np.percentile([r["candidate_decision_ms"] for r in rows], 95)),
        "decision_max_ms": float(max(r["candidate_decision_ms"] for r in rows)),
        "mean_game_total_ms_production": float(np.mean([r["game_total_ms_production"] for r in rows])),
        "mean_game_total_ms_selected": float(np.mean([r["game_total_ms_selected"] for r in rows])),
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_replicates": len(boot), "overlap_audit": overlap,
        "advance_to_serious_opponent_registration": bool(changed/MAIN_N >= .05 and np.mean(delta) >= .02 and ci[0] > 0),
        "main_actions_sha256": sha(MAIN_LOCK), "progress_sha256": sha(PROGRESS),
        "model_sha256": sha(MODEL), "source_freeze_sha256": sha(FREEZE)}
    if RESULT.exists():
        raise FileExistsError(RESULT)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("freeze", "refreeze-v2", "refreeze-v3", "smoke", "pilot", "run"))
    stage = parser.parse_args().stage
    if stage == "freeze":
        freeze()
    elif stage == "refreeze-v2":
        refreeze_v2()
    elif stage == "refreeze-v3":
        refreeze_v3()
    elif stage == "smoke":
        verify_freeze()
        model = init()
        payload, lock = eval_root(SMOKE_SEED, SMOKE_SEED, model)
        result = {"experiment": "M1425", "stage": "smoke_passed", "lock": lock,
            "root_hash": payload["root"]["public_root_hash"], "model_sha256": sha(MODEL)}
        SMOKE.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2, allow_nan=False))
    elif stage == "pilot":
        pilot()
    else:
        main_run()


if __name__ == "__main__":
    main()
