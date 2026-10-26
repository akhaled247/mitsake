"""Profile EX-182 lead court: rust eligibility vs Python depth-2 and cap-hit rate."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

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


def _ex182_agent(seed: int, *, depth2_equity_gap_max: float | None = None) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=EX182_CANDIDATES,
        trials=EX182_TRIALS,
        rollout_depth=EX182_ROLLOUT_DEPTH,
        rollout_depth_ms_cap=EX182_MS_CAP,
        candidate_pool=EX182_POOL,
        reply_eval="max_score",
        rollout_utility="legacy",
        depth2_equity_gap_max=depth2_equity_gap_max,
    )


def _profile_fixture(
    name: str,
    game: Game,
    *,
    seed: int,
    depth2_equity_gap_max: float | None,
) -> dict:
    view = game.public_view(0)
    agent = _ex182_agent(seed, depth2_equity_gap_max=depth2_equity_gap_max)
    rust_eligible = agent._rust_rollout_eligible()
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
        "depth2_equity_gated": stats.depth2_equity_gated,
        "depth2_trials_full": stats.depth2_trials_full,
        "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
        "rollout_elapsed_ms": round(stats.rollout_elapsed_ms, 3),
        "rust_rollout_eligible": rust_eligible,
        "search_path": "rust" if rust_eligible else "python",
    }


def _self_play_decisions(
    game: Game,
    *,
    base_seed: int,
    max_decisions: int,
    depth2_equity_gap_max: float | None,
) -> dict:
    import time

    agents = [
        _ex182_agent(base_seed, depth2_equity_gap_max=depth2_equity_gap_max),
        _ex182_agent(base_seed + 1, depth2_equity_gap_max=depth2_equity_gap_max),
    ]
    cap_hits = 0
    equity_gated = 0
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
        if stats.depth2_equity_gated:
            equity_gated += 1
        rollout_ms_sum += stats.rollout_elapsed_ms
        game.apply(move)
        decisions += 1
    wall_seconds = time.perf_counter() - started
    return {
        "decisions": decisions,
        "depth2_cap_hits": cap_hits,
        "depth2_cap_hit_fraction": round(cap_hits / decisions, 4) if decisions else None,
        "depth2_equity_gated_decisions": equity_gated,
        "depth2_equity_gated_fraction": round(equity_gated / decisions, 4) if decisions else None,
        "rust_rollout_eligible_decisions": rust_eligible_decisions,
        "rust_path_fraction": round(rust_eligible_decisions / decisions, 4) if decisions else None,
        "wall_seconds": round(wall_seconds, 4),
        "mean_rollout_elapsed_ms_per_decision": round(rollout_ms_sum / decisions, 3) if decisions else None,
        "game_over": game.over,
        "final_scores": list(game.scores),
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--depth2-equity-gap-max",
        type=float,
        default=None,
        help="EX-191 knob: search_depth2_equity_gap_max (e.g. 10.0)",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="optional path to write JSON (stdout still printed)",
    )
    parser.add_argument("--self-play-decisions", type=int, default=36)
    args = parser.parse_args()
    gap_max = args.depth2_equity_gap_max

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening_path = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    games = {
        "opening_seed7": Game.load(str(opening_path), lexicon),
        "after_one_greedy_opening": build_after_one_greedy_opening(opening_path, lexicon),
        "empty_bag_8_rack_tiles": _empty_bag_above_exact_cap(lexicon),
    }
    fixture_rows = []
    fixture_cap_hits = 0
    fixture_rust_paths = 0
    for name, game in games.items():
        row = _profile_fixture(name, game, seed=0, depth2_equity_gap_max=gap_max)
        if row["depth2_cap_hit"]:
            fixture_cap_hits += 1
        if row["search_path"] == "rust":
            fixture_rust_paths += 1
        fixture_rows.append(row)

    self_play = _self_play_decisions(
        Game.load(str(opening_path), lexicon),
        base_seed=20263241,
        max_decisions=args.self_play_decisions,
        depth2_equity_gap_max=gap_max,
    )
    probe = _ex182_agent(0, depth2_equity_gap_max=gap_max)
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
            "search_depth2_equity_gap_max": gap_max,
        },
        "code_audit": {
            "rust_rollout_eligible_with_union": probe._rust_rollout_eligible(),
            "rust_rollout_eligible_with_gap_gate": probe._rust_rollout_eligible(),
            "blocking_predicate": "depth2_equity_gap_max no longer blocks rust (M-120)",
            "effective_depth2_path": "rust search_choose_depth2 when eligible else python _evaluate_depth2",
        },
        "fixtures_one_shot": {
            "positions": len(fixture_rows),
            "depth2_cap_hit_fraction": round(fixture_cap_hits / len(fixture_rows), 4),
            "search_path_rust_fraction": round(fixture_rust_paths / len(fixture_rows), 4),
            "rows": fixture_rows,
        },
        "self_play_opening_seed7": self_play,
    }
    text = json.dumps(report, indent=2)
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
