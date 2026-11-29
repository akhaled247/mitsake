"""Seedless NWL23 dispatch and deadline pilot for adaptive parallel depth."""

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

import scrabble_native

M792_SCRIPT = Path(__file__).with_name("m792_seedless_pilot.py")
SPEC = importlib.util.spec_from_file_location("m792_seedless_pilot", M792_SCRIPT)
M792 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M792)

OUT = Path(__file__).with_name("M-793_parallel_late_pilot.json")


def evaluate(view, state_seed, adaptive):
    agent = SearchAgent(
        seed=state_seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        exact_endgame=False,
        adaptive_late_game_depth=adaptive,
        search_parallel_rollouts=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    if move not in generate_plays(view.board, view.rack, view.lexicon):
        raise AssertionError(f"illegal selected move: {notation(view.board, move)}")
    stats = agent.last_stats.to_dict()
    return {
        "move": notation(view.board, move),
        "depth_used": stats["rollout_depth_used"],
        "completed_trials": stats["depth2_trials_full"],
        "fallback_trials": stats["depth2_trials_fallback_depth1"],
        "cap_hit": stats["depth2_cap_hit"],
        "wall_ms": wall_ms,
        "wall_over_cap_ms": max(0.0, wall_ms - 6000.0),
        "parallel_worker_jobs": stats["parallel_worker_jobs"],
        "parallel_root_peak_in_flight": stats["parallel_root_peak_in_flight"],
    }


def run():
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    lexicon_path = ENGINE / "lexicons" / "nwl23.txt"
    lexicon = load_wordlist(lexicon_path)
    positions, source_seeds = M792.collect_positions(lexicon)
    rows = []
    for label, view in positions:
        state_seed = 793100 + int(M792.state_fingerprint(view)[:8], 16)
        base = evaluate(view, state_seed, False)
        treatment = evaluate(view, state_seed, True)
        eligible = 9 <= view.bag_count + view.opponent_rack_size <= 14
        expected_depth = 4 if eligible else 2
        if treatment["depth_used"] != expected_depth:
            raise AssertionError(f"wrong effective depth in {label}")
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
    artifact = {
        "experiment": "M793 adaptive parallel late-depth seedless pilot",
        "source_seeds": source_seeds,
        "lexicon_sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "workers_requested": 16,
        "positions": len(rows),
        "eligible_positions": len(eligible),
        "late_bag_coverage": sorted(row["bag_count"] for row in eligible),
        "late_positions_with_completed_trials": sum(
            row["treatment"]["completed_trials"] > 0 for row in eligible
        ),
        "positions_within_250ms_overrun": sum(value <= 250.0 for value in overruns),
        "maximum_overrun_ms": max(overruns, default=0.0),
        "move_changes": sum(row["move_changed"] for row in eligible),
        "rows": rows,
    }
    artifact["feasibility_pass"] = (
        len(rows) == 12
        and len(eligible) >= 4
        and {2, 3, 4, 5, 6, 7}.issubset(set(artifact["late_bag_coverage"]))
        and artifact["late_positions_with_completed_trials"] > 0
        and artifact["positions_within_250ms_overrun"] >= 11
    )
    OUT.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in artifact.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    run()
