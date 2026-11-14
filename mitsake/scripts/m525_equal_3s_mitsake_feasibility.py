"""Warmed fixed-state feasibility test for Mitsake's equal-3s decision clock."""

from __future__ import annotations

import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation
from scrabble_engine.native_bridge import _ensure_trie


REPO = ROOT.parent
OUTPUT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-525_equal_3s_feasibility.json"
RESULTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-525_equal_3s_mitsake_feasibility_results.md"
SEED_START = 5_071_600
SEED_COUNT = 4
VIEWS_PER_SEED = 8
DEADLINE_MS = 3000.0
ROLLOUT_CAP_MS = 3000.0
RESERVES_MS = (0.0, 750.0)


def build_views(seed: int):
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=seed)
    greedy = GreedyAgent()
    views = []
    while not game.over and len(views) < VIEWS_PER_SEED:
        if game.turn == 0:
            views.append((len(game.history), game.public_view()))
        game.apply(greedy.choose(game.public_view()))
        if game.turn == 1 and len(views) < VIEWS_PER_SEED:
            game.apply(greedy.choose(game.public_view()))
    if len(views) != VIEWS_PER_SEED:
        raise RuntimeError(f"seed {seed}: generated {len(views)} of {VIEWS_PER_SEED} views")
    return views


def make_agent(seed: int, reserve_ms: float) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=12, trials=8, reply_eval="max_score",
        rollout_utility="legacy", rollout_depth=2,
        rollout_depth_ms_cap=ROLLOUT_CAP_MS,
        exact_endgame_tile_threshold=6,
        exact_endgame_keep_completed_action=True,
        exact_endgame_root_order=0,
        reject_score_sacrifice_override=True,
        candidate_pool="equity_score_union",
        total_decision_deadline_ms=DEADLINE_MS,
        search_decision_deadline_reserve_ms=reserve_ms,
    )


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * fraction)))
    return ordered[index]


def run() -> dict:
    states = []
    for trajectory, seed in enumerate(range(SEED_START, SEED_START + SEED_COUNT)):
        states.extend((trajectory, seed, turn, view) for turn, view in build_views(seed))
    warm_started = time.perf_counter()
    _ensure_trie(states[0][3].lexicon)
    warmup_ms = (time.perf_counter() - warm_started) * 1000.0

    rows = []
    experiment_started = time.perf_counter()
    for state_index, (trajectory, seed, source_turn, view) in enumerate(states):
        for repetition in range(2):
            reserves = list(RESERVES_MS)
            if (state_index + repetition) % 2:
                reserves.reverse()
            agent_seed = seed + (state_index % VIEWS_PER_SEED) * 100 + repetition
            for reserve_ms in reserves:
                agent = make_agent(agent_seed, reserve_ms)
                started = time.perf_counter()
                move = agent.choose(view)
                elapsed_ms = (time.perf_counter() - started) * 1000.0
                stats = agent.last_stats
                rows.append({
                    "state_index": state_index, "trajectory": trajectory,
                    "source_seed": seed, "source_turn": source_turn,
                    "repetition": repetition, "reserve_ms": reserve_ms,
                    "decision_elapsed_ms": elapsed_ms, "move": notation(view.board, move),
                    "native_search_call_ms": stats.native_search_call_ms if stats else None,
                    "depth2_effective_cap_ms": stats.depth2_effective_cap_ms if stats else None,
                    "depth2_cap_hit": stats.depth2_cap_hit if stats else None,
                    "depth2_trials_full": stats.depth2_trials_full if stats else None,
                    "exact_seconds": stats.exact_seconds if stats else None,
                    "exact_solves": stats.exact_solves if stats else None,
                    "deadline_overrun_ms": stats.decision_deadline_overrun_ms if stats else None,
                })

    arms = {}
    for reserve in RESERVES_MS:
        arm = [row for row in rows if row["reserve_ms"] == reserve]
        elapsed = [float(row["decision_elapsed_ms"]) for row in arm]
        overruns = [row for row in arm if float(row["deadline_overrun_ms"] or 0.0) > 0.0]
        arms[str(int(reserve))] = {
            "decisions": len(arm), "overruns": len(overruns),
            "overrun_trajectories": sorted({row["trajectory"] for row in overruns}),
            "median_ms": statistics.median(elapsed), "p90_ms": percentile(elapsed, 0.90),
            "max_ms": max(elapsed),
            "depth2_full_trials": sum(int(row["depth2_trials_full"] or 0) for row in arm),
            "cap_hits": sum(bool(row["depth2_cap_hit"]) for row in arm),
        }
    control, treatment = arms["0"], arms["750"]
    all_trajectories = sorted({row["trajectory"] for row in rows})
    passed = (
        len(states) == 32 and all_trajectories == [0, 1, 2, 3]
        and control["overruns"] >= 4
        and treatment["overruns"] == 0
        and treatment["max_ms"] <= DEADLINE_MS
    )
    status = "FEASIBILITY_PASS" if passed else (
        "INSUFFICIENT_STRESS_EXPOSURE" if control["overruns"] < 4 else "FEASIBILITY_FAIL"
    )
    result = {
        "experiment_id": "M-525", "status": status,
        "seed_start": SEED_START, "seed_count": SEED_COUNT,
        "views_per_seed": VIEWS_PER_SEED, "states": len(states),
        "repetitions_per_state_arm": 2,
        "warmup_ms_excluded_from_decisions": warmup_ms,
        "decision_deadline_ms": DEADLINE_MS,
        "rollout_cap_ms": ROLLOUT_CAP_MS,
        "arms": arms,
        "elapsed_seconds": time.perf_counter() - experiment_started,
        "rows": rows,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M525 equal-3s Mitsake feasibility results\n\n"
        f"**Status:** `{status}`. Fixed-state timing only; no strength inference.\n\n"
        f"- States: {len(states)}/32 across trajectories {all_trajectories}; warmup {warmup_ms:.1f}ms.\n"
        f"- Control reserve 0ms: {control['overruns']}/64 over 3,000ms; max {control['max_ms']:.1f}ms.\n"
        f"- Treatment reserve 750ms: {treatment['overruns']}/64 over 3,000ms; max {treatment['max_ms']:.1f}ms.\n"
        f"- Treatment median/p90: {treatment['median_ms']:.1f}/{treatment['p90_ms']:.1f}ms.\n"
        f"- Runtime: {result['elapsed_seconds']:.1f}s.\n\n"
        "Per-decision telemetry is in `M-525_equal_3s_feasibility.json`. A pass authorizes only a separately preregistered game screen.\n",
        encoding="utf-8",
    )
    return result


if __name__ == "__main__":
    summary = run()
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=2))
