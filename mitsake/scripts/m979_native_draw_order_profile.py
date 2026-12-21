"""M-979 traced, one-binary, development-only runtime comparison."""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import m978_native_draw_order_profile as prior

PREREG = prior.EXP / "M-979_native_draw_order_traced_profile_preregistration.md"
FREEZE = prior.EXP / "M-979_source_freeze.json"
RESULT = prior.EXP / "M-979_native_draw_order_profile.json"
COMMAND = r"cd C:\GitHub\scrabble\mitsake; .\.venv\Scripts\python.exe scripts\m979_native_draw_order_profile.py --run"


def audit(stats: object, wall: int) -> tuple[dict, tuple | None]:
    ids = getattr(stats, "depth2_candidate_root_ids", None)
    visits = getattr(stats, "depth2_candidate_visits", None)
    ids = list(ids) if isinstance(ids, (list, tuple)) else []
    visits = list(visits) if isinstance(visits, (list, tuple)) else []
    n = len(ids)
    full = getattr(stats, "depth2_trials_full", None)
    fallback = getattr(stats, "depth2_trials_fallback_depth1", None)
    cap = getattr(stats, "depth2_cap_hit", None)
    checks = {
        "stats": stats is not None,
        "trace": 12 <= n <= 24 and len(ids) == len(set(ids)) and len(visits) == n,
        "root_count": 12 <= n <= 24,
        "visit_length": len(visits) == n,
        "visits_eight": len(visits) == n and all(type(v) is int and v == 8 for v in visits),
        "full_trials": type(full) is int and full == 8 * n,
        "visit_sum": all(type(v) is int for v in visits) and sum(visits) == 8 * n
                     and sum(visits) == full,
        "fallback": type(fallback) is int and fallback == 0,
        "cap": cap is False,
        "wall": type(wall) is int and math.isfinite(wall) and wall > 0,
    }
    counters = {
        "root_count": n, "visit_length": len(visits),
        "full_trials": full, "sum_visits": sum(visits) if all(type(v) is int for v in visits) else None,
        "fallback": fallback, "cap": cap, "wall_ns": wall,
    }
    return {"checks": checks, "counters": counters,
            "failed_checks": [key for key, ok in checks.items() if not ok]}, (
                tuple(ids), tuple(visits)
            ) if all(checks.values()) else None


def sources() -> dict[str, str]:
    # M-978 already validates all M-977 native/Python dependencies and the inputs.
    current = prior.source_snapshot()
    old = json.loads(prior.FREEZE.read_text(encoding="utf-8"))
    if current != old["sources"] or prior.sha(prior.OLD_FREEZE) != old["m977_freeze_sha256"]:
        raise RuntimeError("previous source freeze changed")
    current[PREREG.relative_to(prior.ROOT).as_posix()] = prior.sha(PREREG)
    current[Path(__file__).relative_to(prior.ROOT).as_posix()] = prior.sha(Path(__file__))
    return dict(sorted(current.items()))


def verify(freeze: dict) -> None:
    prior.verify(json.loads(prior.FREEZE.read_text(encoding="utf-8")))
    if (sources() != freeze["sources"]
            or prior.sha(prior.FREEZE) != freeze["m978_freeze_sha256"]
            or prior.sha(prior.binary_path()) != prior.EXPECTED_BINARY
            or str(prior.binary_path()) != freeze["binary_path"]
            or prior.env() != freeze["build_env"]):
        raise RuntimeError("M-979 source/binary/input freeze changed")


def preflight() -> None:
    if FREEZE.exists() or RESULT.exists():
        raise FileExistsError("M-979 freeze/result already exists")
    prior.inputs()
    old = json.loads(prior.FREEZE.read_text(encoding="utf-8"))
    prior.verify(old)
    import scrabble_native
    if not callable(getattr(scrabble_native, "_diagnostic_m977_repeated_serial_shuffle", None)):
        raise RuntimeError("control switch missing")
    agents_source = (prior.PKG / "scrabble_engine" / "agents.py").read_text(encoding="utf-8")
    bridge_source = (prior.PKG / "scrabble_engine" / "native_bridge.py").read_text(encoding="utf-8")
    if not all(token in agents_source for token in ("decision_trace: bool = False",
                                                     "self.decision_trace = decision_trace")):
        raise RuntimeError("trace constructor unavailable")
    if not all(token in bridge_source for token in (
        'bool(getattr(agent, "decision_trace", False))',
        "stats.depth2_candidate_root_ids = [str(value) for value in candidate_root_ids]",
        "stats.depth2_candidate_visits = list(candidate_visits)",
    )):
        raise RuntimeError("trace-to-SearchStats bridge unavailable")
    current = sources()
    freeze = {
        "sources": current, "m978_freeze_sha256": prior.sha(prior.FREEZE),
        "binary_path": str(prior.binary_path()), "binary_sha256": prior.EXPECTED_BINARY,
        "build_env": prior.env(), "python": old["python"], "platform": old["platform"],
        "rustc": old["rustc"], "cargo": old["cargo"], "command": COMMAND,
    }
    verify(freeze)
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")


def summarize(pairs: list[dict]) -> dict:
    if len(pairs) != 60 or {p["position_index"] for p in pairs} != set(range(20)):
        raise RuntimeError("incomplete pairs")
    logs = [
        statistics.median(
            math.log(p["treatment"]["wall_ns"] / p["control"]["wall_ns"])
            for p in pairs if p["position_index"] == i
        ) for i in range(20)
    ]
    rng = random.Random(977)
    boots = sorted(math.exp(statistics.mean(logs[rng.randrange(20)] for _ in range(20)))
                   for _ in range(10_000))
    ratio = math.exp(statistics.mean(logs))
    return {
        "n_positions": 20, "n_pairs": 60,
        "position_ratios": [math.exp(v) for v in logs],
        "geometric_wall_ratio": ratio,
        "position_bootstrap_ci95": [boots[249], boots[9749]],
        "total_wall_ns_by_arm": {
            arm: sum(p[arm]["wall_ns"] for p in pairs) for arm in ("control", "treatment")
        },
        "verdict": ("EVALUATE_MORE" if ratio <= 0.95 and boots[9749] < 1
                    else "NO_SUPPORT_FOR_MEANINGFUL_DECISION_TIME_GAIN"),
    }


def run() -> None:
    if RESULT.exists():
        raise FileExistsError(RESULT)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    verify(freeze)
    import scrabble_native
    from scripts.m950_common_world_stability import restore
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie

    switch = getattr(scrabble_native, "_diagnostic_m977_repeated_serial_shuffle", None)
    if not callable(switch):
        raise RuntimeError("control switch missing")
    lex = get_cached_lexicon(str(prior.LEX))
    _ensure_trie(lex)
    rows = [json.loads(line) for line in prior.POSITIONS.read_text(encoding="utf-8").splitlines()]
    if len(rows) != 20:
        raise RuntimeError("position count mismatch")
    views = [restore(row, lex) for row in rows]
    verify(freeze)
    result: dict = {"id": "M-979", "status": "RUNNING", "freeze_sha256": prior.sha(FREEZE),
                    "binary_sha256": freeze["binary_sha256"], "pairs": []}
    try:
        for i, view in enumerate(views):
            position_census = None
            for repeat in range(3):
                pair: dict = {"position_index": i, "repeat": repeat}
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                pair_census = None
                for arm in order:
                    verify(freeze)
                    switch(arm == "control")
                    try:
                        agent = SearchAgent(
                            seed=979000 + i * 10 + repeat, candidates=12, trials=8,
                            rollout_depth=2, candidate_pool="equity_score_union",
                            rollout_depth_ms_cap=120000.0, exact_endgame=False,
                            depth2_inner_eval="score", depth2_transition="legacy",
                            depth2_objective="spread", search_depth2_allocator="uniform",
                            pair_trial_samples=False, search_parallel_rollouts=False,
                            isolated_trial_sampling=True, decision_trace=True,
                        )
                        start = time.perf_counter_ns()
                        agent.choose(view)
                        wall = time.perf_counter_ns() - start
                    finally:
                        switch(False)
                    check, census = audit(agent.last_stats, wall)
                    if census is not None and pair_census is not None:
                        check["checks"]["pair_census"] = census == pair_census
                    if census is not None and position_census is not None:
                        check["checks"]["position_census"] = census[0] == position_census
                    check["failed_checks"] = [k for k, ok in check["checks"].items() if not ok]
                    if check["failed_checks"]:
                        result["status"] = "INTEGRITY_STOP"
                        result["failure"] = {"position_index": i, "repeat": repeat, "arm": arm, **check}
                        raise RuntimeError("decision integrity failure")
                    pair[arm] = {"wall_ns": wall, "root_count": check["counters"]["root_count"],
                                 "full_trials": check["counters"]["full_trials"]}
                    if pair_census is None:
                        pair_census = census
                    if position_census is None:
                        position_census = census[0]
                    verify(freeze)
                result["pairs"].append(pair)
        verify(freeze)
        result["summary"] = summarize(result["pairs"])
        result["status"] = "COMPLETE"
    except Exception:
        result["status"] = "INTEGRITY_STOP"
        raise
    finally:
        switch(False)
        RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--run", action="store_true")
    args = parser.parse_args()
    preflight() if args.preflight else run()
