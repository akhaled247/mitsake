"""M-980: frozen native whole-decision draw-order comparison, outcome blind."""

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

PREREG = prior.EXP / "M-980_native_dispatch_draw_order_preregistration.md"
FREEZE = prior.EXP / "M-980_source_freeze.json"
RESULT = prior.EXP / "M-980_native_draw_order_profile.json"
COMMAND = r"cd C:\GitHub\scrabble\mitsake; .\.venv\Scripts\python.exe scripts\m980_native_draw_order_profile.py --run"
TEST = prior.PKG / "tests" / "test_m980_native_draw_order_profile.py"


def sources() -> dict[str, str]:
    # M-977's manifest enumerates the crate and all Python engine dependencies.
    current = prior.source_snapshot()
    current[PREREG.relative_to(prior.ROOT).as_posix()] = prior.sha(PREREG)
    current[Path(__file__).relative_to(prior.ROOT).as_posix()] = prior.sha(Path(__file__))
    current[TEST.relative_to(prior.ROOT).as_posix()] = prior.sha(TEST)
    return dict(sorted(current.items()))


def verify(freeze: dict) -> None:
    prior.inputs()
    if (sources() != freeze["sources"]
            or prior.sha(prior.OLD_FREEZE) != freeze["m977_freeze_sha256"]
            or str(prior.binary_path()) != freeze["binary_path"]
            or prior.sha(prior.binary_path()) != freeze["binary_sha256"]
            or prior.sha(prior.binary_path()) != prior.EXPECTED_BINARY
            or prior.env() != freeze["build_env"]
            or sys.version != freeze["python"]
            or prior.platform.platform() != freeze["platform"]
            or prior.subprocess.check_output(["rustc", "--version"], text=True).strip() != freeze["rustc"]
            or prior.subprocess.check_output(["cargo", "--version"], text=True).strip() != freeze["cargo"]):
        raise RuntimeError("M-980 source/binary/input/runtime freeze mismatch")


def make_agent(seed: int):
    from scrabble_engine.agents import SearchAgent

    return SearchAgent(
        seed=seed, candidates=12, trials=8, rollout_depth=2,
        candidate_pool="equity_score_union", rollout_depth_ms_cap=120000.0,
        exact_endgame=False, depth2_inner_eval="score", depth2_transition="legacy",
        depth2_objective="spread", search_depth2_allocator="uniform",
        pair_trial_samples=False, search_parallel_rollouts=False,
        isolated_trial_sampling=False, decision_trace=True,
    )


def dispatch_check(agent) -> dict[str, bool]:
    from scrabble_engine.agents import rust_engine_enabled

    return {
        "rust_engine_enabled": rust_engine_enabled() is True,
        "rust_rollout_eligible": agent._rust_rollout_eligible() is True,
    }


def switch_check() -> object:
    import scrabble_native

    switch = getattr(scrabble_native, "_diagnostic_m977_repeated_serial_shuffle", None)
    source = (prior.PKG / "scrabble_native" / "src" / "search.rs").read_text(encoding="utf-8")
    if not callable(switch) or not all(token in source for token in (
        "!M977_REPEATED_SERIAL_SHUFFLE.with(Cell::get)",
        "serial_world_draw_order(py, bag_scratch, rng)?",
        "let (drawn, new_rng) = draw_tiles(py, bag_scratch, need, rng)?",
    )):
        raise RuntimeError("BLOCKED_CONTROL: native serial branch or private control absent")
    return switch


def preflight() -> None:
    if FREEZE.exists() or RESULT.exists():
        raise FileExistsError("M-980 freeze/result already exists")
    prior.inputs()
    previous = json.loads(prior.OLD_FREEZE.read_text(encoding="utf-8"))
    if (prior.sha(prior.binary_path()) != prior.EXPECTED_BINARY
            or str(prior.binary_path()) != previous["binary_path"]):
        raise RuntimeError("binary differs from M-977: separate prospective rebuild/refreeze required")
    switch = switch_check()
    try:
        for enabled in (True, False):
            switch(enabled)
            if not all(dispatch_check(make_agent(980000)).values()):
                raise RuntimeError("BLOCKED_DISPATCH: Rust rollout ineligible before timing")
    finally:
        switch(False)
    freeze = {
        "sources": sources(),
        "m977_freeze_sha256": prior.sha(prior.OLD_FREEZE),
        "binary_path": str(prior.binary_path()),
        "binary_sha256": prior.sha(prior.binary_path()),
        "python": sys.version, "platform": prior.platform.platform(),
        "rustc": prior.subprocess.check_output(["rustc", "--version"], text=True).strip(),
        "cargo": prior.subprocess.check_output(["cargo", "--version"], text=True).strip(),
        "build_env": prior.env(), "command": COMMAND,
    }
    verify(freeze)
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print("M-980 FREEZE", prior.sha(FREEZE), len(freeze["sources"]), flush=True)


def audit(stats: object, wall: int) -> tuple[dict, tuple | None]:
    ids = getattr(stats, "depth2_candidate_root_ids", None)
    visits = getattr(stats, "depth2_candidate_visits", None)
    ids = list(ids) if isinstance(ids, (list, tuple)) else []
    visits = list(visits) if isinstance(visits, (list, tuple)) else []
    n = len(ids)
    full = getattr(stats, "depth2_trials_full", None)
    fallback = getattr(stats, "depth2_trials_fallback_depth1", None)
    cap = getattr(stats, "depth2_cap_hit", None)
    native_ms = getattr(stats, "native_search_call_ms", None)
    depth = getattr(stats, "rollout_depth_used", None)
    valid_visits = all(type(v) is int for v in visits)
    checks = {
        "stats": stats is not None,
        "root_count": 12 <= n <= 24,
        "root_ids_unique": len(ids) == len(set(ids)) if all(isinstance(v, str) for v in ids) else False,
        "visit_length": len(visits) == n and n > 0,
        "visits_eight": n > 0 and len(visits) == n and valid_visits and all(v == 8 for v in visits),
        "full_trials": type(full) is int and full == 8 * n and n > 0,
        "visit_sum": valid_visits and n > 0 and sum(visits) == full == 8 * n,
        "fallback": type(fallback) is int and fallback == 0,
        "cap": cap is False,
        "wall": type(wall) is int and wall > 0 and math.isfinite(wall),
        "native_call": type(native_ms) in (int, float) and math.isfinite(native_ms) and native_ms > 0,
        "rollout_depth": type(depth) is int and depth == 2,
    }
    counters = {
        "root_count": n, "visit_length": len(visits), "full_trials": full,
        "sum_visits": sum(visits) if valid_visits else None,
        "fallback": fallback, "cap": cap, "wall_ns": wall,
        "native_search_call_ms": native_ms, "rollout_depth_used": depth,
    }
    report = {"checks": checks, "counters": counters,
              "failed_checks": [name for name, ok in checks.items() if not ok]}
    return report, (tuple(ids), tuple(visits)) if all(checks.values()) else None


def summarize(pairs: list[dict]) -> dict:
    if (len(pairs) != 60
            or {(p["position_index"], p["repeat"]) for p in pairs}
            != {(i, r) for i in range(20) for r in range(3)}):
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
        "geometric_wall_ratio": ratio, "position_bootstrap_ci95": [boots[249], boots[9749]],
        "total_wall_ns_by_arm": {
            arm: sum(p[arm]["wall_ns"] for p in pairs) for arm in ("control", "treatment")
        },
        "total_full_trials_by_arm": {
            arm: sum(p[arm]["full_trials"] for p in pairs) for arm in ("control", "treatment")
        },
        "verdict": ("EVALUATE_MORE" if ratio <= 0.95 and boots[9749] < 1.0
                    else "NO_SUPPORT_FOR_MEANINGFUL_DECISION_TIME_GAIN"),
    }


def run() -> None:
    if RESULT.exists():
        raise FileExistsError(RESULT)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    verify(freeze)
    switch = switch_check()
    from scripts.m950_common_world_stability import restore
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie

    # Dispatch eligibility is checked before any choose, not inferred from a trace afterward.
    for arm in (True, False):
        switch(arm)
        if not all(dispatch_check(make_agent(980000)).values()):
            switch(False)
            raise RuntimeError("BLOCKED_DISPATCH: Rust rollout ineligible before timing")
    switch(False)
    lex = get_cached_lexicon(str(prior.LEX))
    _ensure_trie(lex)
    rows = [json.loads(line) for line in prior.POSITIONS.read_text(encoding="utf-8").splitlines()]
    if len(rows) != 20:
        raise RuntimeError("position count mismatch")
    views = [restore(row, lex) for row in rows]
    verify(freeze)
    result: dict = {"id": "M-980", "status": "RUNNING", "freeze_sha256": prior.sha(FREEZE),
                    "binary_sha256": freeze["binary_sha256"], "pairs": []}
    try:
        for i, view in enumerate(views):
            position_ids = None
            for repeat in range(3):
                pair: dict = {"position_index": i, "repeat": repeat}
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                pair_census = None
                for arm in order:
                    verify(freeze)
                    switch(arm == "control")
                    try:
                        agent = make_agent(980000 + i * 10 + repeat)
                        eligibility = dispatch_check(agent)
                        if not all(eligibility.values()):
                            result["status"] = "BLOCKED_DISPATCH"
                            result["failure"] = {"position_index": i, "repeat": repeat, "arm": arm,
                                                 "checks": eligibility}
                            raise RuntimeError("BLOCKED_DISPATCH")
                        start = time.perf_counter_ns()
                        try:
                            agent.choose(view)
                        except Exception as exc:
                            result["status"] = "INTEGRITY_STOP"
                            result["failure"] = {"position_index": i, "repeat": repeat, "arm": arm,
                                                 "exception_type": type(exc).__name__}
                            raise
                        wall = time.perf_counter_ns() - start
                    finally:
                        switch(False)
                    check, census = audit(agent.last_stats, wall)
                    check["checks"]["pair_census"] = pair_census is None or census == pair_census
                    check["checks"]["position_ids"] = position_ids is None or (
                        census is not None and census[0] == position_ids)
                    check["failed_checks"] = [k for k, ok in check["checks"].items() if not ok]
                    if check["failed_checks"]:
                        result["status"] = "INTEGRITY_STOP"
                        result["failure"] = {"position_index": i, "repeat": repeat, "arm": arm, **check}
                        raise RuntimeError("decision integrity failure")
                    pair[arm] = {"wall_ns": wall, "root_count": check["counters"]["root_count"],
                                 "full_trials": check["counters"]["full_trials"],
                                 "native_search_call_ms": check["counters"]["native_search_call_ms"]}
                    if pair_census is None:
                        pair_census = census
                    if position_ids is None:
                        position_ids = census[0]
                    verify(freeze)
                result["pairs"].append(pair)
        verify(freeze)
        result["summary"] = summarize(result["pairs"])
        result["status"] = "COMPLETE"
    except Exception as exc:
        if result["status"] == "RUNNING":
            result["status"] = "INTEGRITY_STOP"
            result["failure"] = {"exception_type": type(exc).__name__}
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
