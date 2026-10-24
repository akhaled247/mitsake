"""Profile EX-182 lead court: rust eligibility vs Python depth-2 and cap-hit rate."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scripts.profile_search_three_positions import _empty_bag_above_exact_cap

# Frozen EX-182 lead court (union + depth-2 @ 1200 ms, k=12, trials=8).
EX182_CANDIDATES = 12
EX182_TRIALS = 8
EX182_ROLLOUT_DEPTH = 2
EX182_MS_CAP = 1200.0
EX182_POOL = "equity_score_union"
FROZEN_COURT = "EX-182"


def _git_head() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT.parent,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except OSError:
        return None
    return None


def _ex182_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=EX182_CANDIDATES,
        trials=EX182_TRIALS,
        rollout_depth=EX182_ROLLOUT_DEPTH,
        rollout_depth_ms_cap=EX182_MS_CAP,
        candidate_pool=EX182_POOL,
        reply_eval="max_score",
        rollout_utility="legacy",
    )


def _profile_fixture(name: str, game: Game, *, seed: int) -> dict:
    view = game.public_view(0)
    agent = _ex182_agent(seed)
    chosen = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    return {
        "name": name,
        "exact_eligible": public_view_exact_eligible(view),
        "root_legal_moves": stats.root_legal_moves,
        "wall_seconds": round(stats.wall_seconds, 6),
        "chosen_notation": notation(view.board, chosen),
        "depth2_cap_hit": stats.depth2_cap_hit,
        "depth2_trials_full": stats.depth2_trials_full,
        "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
        "rollout_elapsed_ms": round(stats.rollout_elapsed_ms, 3),
        "rust_rollout_eligible": agent._rust_rollout_eligible(),
        "search_path": "rust" if agent._rust_rollout_eligible() else "python",
    }


def _self_play_decisions(game: Game, *, base_seed: int, max_decisions: int) -> dict:
    import time

    agents = [_ex182_agent(base_seed), _ex182_agent(base_seed + 1)]
    cap_hits = 0
    decisions = 0
    rust_eligible_decisions = 0
    rollout_ms_sum = 0.0
    started = time.perf_counter()
    while not game.over and decisions < max_decisions:
        player = game.turn
        agent = agents[player]
        view = game.public_view(player)
        if agent._rust_rollout_eligible():
            rust_eligible_decisions += 1
        move = agent.choose(view)
        stats = agent.last_stats
        assert stats is not None
        if stats.depth2_cap_hit:
            cap_hits += 1
        rollout_ms_sum += stats.rollout_elapsed_ms
        game.apply(move)
        decisions += 1
    wall_seconds = time.perf_counter() - started
    return {
        "decisions": decisions,
        "depth2_cap_hits": cap_hits,
        "depth2_cap_hit_fraction": round(cap_hits / decisions, 4) if decisions else None,
        "rust_rollout_eligible_decisions": rust_eligible_decisions,
        "wall_seconds": round(wall_seconds, 4),
        "mean_rollout_elapsed_ms_per_decision": round(rollout_ms_sum / decisions, 3) if decisions else None,
        "game_over": game.over,
        "final_scores": list(game.scores),
    }


def main() -> None:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening_path = ROOT / "AI_Vault" / "experiments" / "sample_opening.json"
    games = {
        "opening_seed7": Game.load(str(opening_path), lexicon),
        "after_one_greedy_opening": build_after_one_greedy_opening(opening_path, lexicon),
        "empty_bag_8_rack_tiles": _empty_bag_above_exact_cap(lexicon),
    }
    fixture_rows = []
    fixture_cap_hits = 0
    for name, game in games.items():
        row = _profile_fixture(name, game, seed=0)
        if row["depth2_cap_hit"]:
            fixture_cap_hits += 1
        fixture_rows.append(row)

    self_play = _self_play_decisions(
        Game.load(str(opening_path), lexicon),
        base_seed=20263241,
        max_decisions=36,
    )
    probe = _ex182_agent(0)
    report = {
        "git_head": _git_head(),
        "scrabble_engine": os.environ.get("SCRABBLE_ENGINE", "rust"),
        "lexicon": lexicon.name,
        "frozen_court": FROZEN_COURT,
        "kwargs": {
            "search_candidates": EX182_CANDIDATES,
            "search_trials": EX182_TRIALS,
            "search_rollout_depth": EX182_ROLLOUT_DEPTH,
            "search_rollout_depth_ms_cap": EX182_MS_CAP,
            "search_candidate_pool": EX182_POOL,
        },
        "code_audit": {
            "rust_rollout_eligible_with_union": probe._rust_rollout_eligible(),
            "blocking_predicate": "candidate_pool in ('equity', 'equity_score_union') for _rust_rollout_eligible()",
            "effective_depth2_path": "rust search_choose_depth2 when eligible else python _evaluate_depth2",
        },
        "fixtures_one_shot": {
            "positions": len(fixture_rows),
            "depth2_cap_hit_fraction": round(fixture_cap_hits / len(fixture_rows), 4),
            "rows": fixture_rows,
        },
        "self_play_opening_seed7": self_play,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
