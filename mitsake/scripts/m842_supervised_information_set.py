"""M842: supervise a fresh local M839-style feasibility diagnostic."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE_SEEDS = tuple(range(8421001, 8421011))
CHILD_CAP_SECONDS = 120.0
COOPERATIVE_CAP_SECONDS = 105.0
M839_SOURCE = ROOT / "mitsake" / "scripts" / "m839_scrabble_second_decision.py"
M839_FREEZE = EXPERIMENTS / "M-839_source_freeze.json"
M839_SOURCE_HASH = "e5bd0277dd3ad4de4a3b5f00e8e0ccfd89aec1e2360d49dfbc8bb4c0c91fe19d"
LEXICON_HASH = "fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b"


def verify_reference_sources() -> dict:
    frozen = json.loads(M839_FREEZE.read_text(encoding="utf-8-sig"))
    frozen_sources = {}
    for relative, expected in frozen["source_sha256"].items():
        path = ROOT / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        frozen_sources[relative] = {"expected": expected, "actual": actual, "match": actual == expected}
    checks = {
        "all_m839_frozen_sources_match": all(row["match"] for row in frozen_sources.values()),
        "m839_script_matches_frozen_source": frozen_sources[
            "mitsake/scripts/m839_scrabble_second_decision.py"
        ]["match"] and frozen["source_sha256"][
            "mitsake/scripts/m839_scrabble_second_decision.py"
        ] == M839_SOURCE_HASH,
        "local_lexicon_matches_frozen_source": frozen_sources[
            "mitsake/lexicons/nwl23.txt"
        ]["match"] and frozen["source_sha256"]["mitsake/lexicons/nwl23.txt"] == LEXICON_HASH,
        "fresh_seed_frame": SOURCE_SEEDS == tuple(range(8421001, 8421011)),
    }
    return {"checks": checks, "frozen_source_audit": frozen_sources, "pass": all(checks.values())}


def preflight() -> dict:
    refs = verify_reference_sources()
    if SOURCE_SEEDS[0] == 8391001 or SOURCE_SEEDS[-1] == 8391010:
        raise AssertionError("M839 retired seed frame must not be reused")
    return {
        "experiment_id": "M-842",
        "status": "PASS" if refs["pass"] else "FAIL",
        "reference_sources": refs,
        "source_seeds": list(SOURCE_SEEDS),
        "supervised_child_wall_cap_seconds": CHILD_CAP_SECONDS,
        "cooperative_child_cap_seconds": COOPERATIVE_CAP_SECONDS,
        "nwl23_loaded_for_game": False,
        "seed_frame_touched": False,
        "game_evaluations": 0,
    }


def _worker(output: Path) -> int:
    refs = verify_reference_sources()
    if not refs["pass"]:
        raise RuntimeError(f"M842 source verification failed: {refs}")

    from scrabble_engine.game import Game
    from scrabble_engine.moves import generate_plays
    from scripts import m839_scrabble_second_decision as m839

    m839.SEEDS = SOURCE_SEEDS
    m839.WALL_CAP_SECONDS = COOPERATIVE_CAP_SECONDS
    start = time.perf_counter()
    apply_original = Game.apply
    progress = {"applied_moves": 0, "seed": None}

    def apply_with_progress(game, action):
        result = apply_original(game, action)
        progress["applied_moves"] += 1
        if progress["applied_moves"] % 10 == 0:
            row = {
                "event": "SOURCE_PROGRESS",
                "applied_moves": progress["applied_moves"],
                "elapsed_seconds": round(time.perf_counter() - start, 3),
            }
            print(json.dumps(row, sort_keys=True), flush=True)
        return result

    Game.apply = apply_with_progress
    eligible_original = m839._eligible

    def eligible_with_opponent_reply(game):
        ok, candidates = eligible_original(game)
        if not ok:
            return False, []
        qualifying = []
        for move in candidates:
            child = copy.deepcopy(game)
            child.apply(move)
            drew = min(len(move.placements), 3)
            if drew >= 3:
                continue
            if generate_plays(child.board, child.racks[child.turn], child.lexicon):
                qualifying.append(move)
            if len(qualifying) == 2:
                break
        return len(qualifying) >= 2, qualifying

    m839._eligible = eligible_with_opponent_reply
    try:
        print(json.dumps({"event": "WORKER_START", "seeds": list(SOURCE_SEEDS)}, sort_keys=True), flush=True)
        game, root_moves, acquisition = m839.acquire_fixture()
    except TimeoutError as exc:
        result = {
            "experiment_id": "M-842",
            "status": "RESOURCE_STOP",
            "stage": "fixture_acquisition",
            "error": str(exc),
            "source_progress": progress,
            "elapsed_seconds": time.perf_counter() - start,
            "reference_sources": refs,
            "nwl23": True,
            "macondo": False,
        }
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"event": "WORKER_RESULT", "status": result["status"]}), flush=True)
        return 2
    finally:
        Game.apply = apply_original
        m839._eligible = eligible_original

    print(json.dumps({
        "event": "FIXTURE_ACQUIRED",
        "seed": acquisition["fixture"]["source_seed"],
        "plies": acquisition["fixture"]["source_plies"],
    }, sort_keys=True), flush=True)
    try:
        result = m839.run_diagnostic(game, root_moves)
        result["experiment_id"] = "M-842"
        result["fixture"] = acquisition["fixture"]
        result["seed_scan"] = acquisition["seed_scan"]
        result["reference_sources"] = refs
    except Exception as exc:
        result = {
            "experiment_id": "M-842",
            "status": "CORRECTNESS_FAILURE" if isinstance(exc, (AssertionError, RuntimeError)) else "RUNNER_ERROR",
            "stage": "exact_information_set_diagnostic",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "fixture": acquisition["fixture"],
            "seed_scan": acquisition["seed_scan"],
            "reference_sources": refs,
            "nwl23": True,
            "macondo": False,
        }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"event": "WORKER_RESULT", "status": result["status"]}), flush=True)
    return 0 if result.get("all_gates_pass") else 2


def run_parent(output: Path, worker: bool = False) -> dict:
    from scripts.m841_process_watchdog import supervise

    worker_output = output.with_name("M-842_child_result.json")
    if worker_output.exists():
        worker_output.unlink()
    worker_dir = output.parent / "M-842_children" / "worker"
    started = time.perf_counter()
    supervised = supervise(
        [sys.executable, "-u", str(Path(__file__).resolve()), "--worker", "--output", str(worker_output)],
        cwd=ROOT,
        log_dir=worker_dir,
        timeout_seconds=CHILD_CAP_SECONDS,
    )
    child_result = None
    if worker_output.exists():
        child_result = json.loads(worker_output.read_text(encoding="utf-8"))
    status = (
        child_result.get("status", "RUNNER_ERROR") if child_result
        else "RESOURCE_STOP" if supervised["timed_out"]
        else "RUNNER_ERROR"
    )
    result = {
        "experiment_id": "M-842",
        "status": status,
        "supervisor": supervised,
        "child_result": child_result,
        "parent_elapsed_seconds": time.perf_counter() - started,
        "child_reaped": supervised.get("child_reaped", not supervised["timed_out"]),
        "source_seeds": list(SOURCE_SEEDS),
        "nwl23_local_only": True,
        "macondo_used": False,
        "official_seeds_used": False,
        "strength_evidence": False,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--output", type=Path, default=EXPERIMENTS / "M-842_results.json")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.preflight:
        result = preflight()
        print(json.dumps(result, indent=2))
        if result["status"] != "PASS":
            raise SystemExit(2)
    elif args.worker:
        raise SystemExit(_worker(args.output))
    else:
        result = run_parent(args.output)
        print(json.dumps(result, indent=2))
        if result["status"] not in {"FEASIBILITY_PASS", "RESOURCE_STOP", "FIXTURE_SHORTFALL"}:
            raise SystemExit(2)


if __name__ == "__main__":
    main()
