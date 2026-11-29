"""M795 seedless feasibility pilot for adaptive parallel six-ply depth."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
os.environ["SCRABBLE_ENGINE"] = "rust"
os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "16"

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import generate_plays, notation

M792_SCRIPT = Path(__file__).with_name("m792_seedless_pilot.py")
SPEC = importlib.util.spec_from_file_location("m792_seedless_pilot", M792_SCRIPT)
M792 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M792)

OUT = Path(__file__).with_name("M-795_six_ply_seedless_pilot.json")


def evaluate(view, state_seed, adaptive):
    agent = SearchAgent(
        seed=state_seed,
        candidates=12,
        trials=16,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        exact_endgame=False,
        adaptive_late_game_depth=adaptive,
        adaptive_late_game_depth_plies=6,
        search_parallel_rollouts=True,
    )
    started = time.perf_counter()
    cpu_started = time.process_time()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    process_cpu_ms = (time.process_time() - cpu_started) * 1000.0
    if move not in generate_plays(view.board, view.rack, view.lexicon):
        raise AssertionError(f"illegal selected move: {notation(view.board, move)}")
    stats = agent.last_stats.to_dict()
    return {
        "move": notation(view.board, move),
        "legal": True,
        "depth_used": stats["rollout_depth_used"],
        "completed_trials": stats["depth2_trials_full"],
        "fallback_trials": stats["depth2_trials_fallback_depth1"],
        "cap_hit": stats["depth2_cap_hit"],
        "wall_ms": wall_ms,
        "process_cpu_ms": process_cpu_ms,
        "wall_over_cap_ms": max(0.0, wall_ms - 6000.0),
        "parallel_worker_jobs": stats["parallel_worker_jobs"],
    }


def run():
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    lexicon_path = ENGINE / "lexicons" / "nwl23.txt"
    lexicon = load_wordlist(lexicon_path)
    positions, source_seeds = M792.collect_positions(lexicon)
    rows = []
    for label, view in positions:
        state_seed = 795100 + int(M792.state_fingerprint(view)[:8], 16)
        base = evaluate(view, state_seed, False)
        treatment = evaluate(view, state_seed, True)
        eligible = 9 <= view.bag_count + view.opponent_rack_size <= 14
        expected_depth = 6 if eligible else 2
        if treatment["depth_used"] != expected_depth:
            raise AssertionError(f"wrong effective depth in {label}")
        if not base["legal"] or not treatment["legal"]:
            raise AssertionError(f"illegal move in {label}")
        if sum(base["parallel_worker_jobs"]) <= 0:
            raise AssertionError(f"parallel control did no worker work in {label}")
        if sum(treatment["parallel_worker_jobs"]) <= 0:
            raise AssertionError(f"parallel treatment did no worker work in {label}")
        rows.append(
            {
                "label": label,
                "bag_count": view.bag_count,
                "tiles_unseen": view.bag_count + view.opponent_rack_size,
                "eligible": eligible,
                "base": base,
                "treatment": treatment,
                "move_changed": base["move"] != treatment["move"],
            }
        )
        print(json.dumps(rows[-1], sort_keys=True), flush=True)
    eligible = [row for row in rows if row["eligible"]]
    overruns = [
        max(row["base"]["wall_over_cap_ms"], row["treatment"]["wall_over_cap_ms"])
        for row in rows
    ]
    eligible_failures = sum(
        row["treatment"]["fallback_trials"] > 0 or row["treatment"]["cap_hit"]
        for row in eligible
    )
    artifact = {
        "experiment": "M795 adaptive parallel six-ply seedless feasibility pilot",
        "source_seeds": source_seeds,
        "lexicon_sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "workers_requested": 16,
        "candidates": 12,
        "trials": 16,
        "rollout_cap_ms": 6000,
        "positions": len(rows),
        "eligible_positions": len(eligible),
        "late_bag_coverage": sorted(row["bag_count"] for row in eligible),
        "late_positions_with_completed_trials": sum(
            row["treatment"]["completed_trials"] > 0 for row in eligible
        ),
        "eligible_decisions_with_cap_or_fallback": eligible_failures,
        "eligible_decision_cap_or_fallback_rate": eligible_failures / max(1, len(eligible)),
        "positions_within_250ms_overrun": sum(value <= 250.0 for value in overruns),
        "maximum_overrun_ms": max(overruns, default=0.0),
        "move_changes": sum(row["move_changed"] for row in eligible),
        "rows": rows,
    }
    artifact["feasibility_pass"] = (
        len(rows) == 12
        and len(eligible) == 6
        and {2, 3, 4, 5, 6, 7}.issubset(set(artifact["late_bag_coverage"]))
        and artifact["late_positions_with_completed_trials"] == len(eligible)
        and artifact["eligible_decision_cap_or_fallback_rate"] <= 0.05
        and artifact["positions_within_250ms_overrun"] == len(rows)
    )
    OUT.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in artifact.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    run()
