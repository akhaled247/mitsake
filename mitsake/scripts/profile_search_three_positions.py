"""Profile one SearchAgent.choose on three fixed positions (session 18)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.game import ENDGAME_DOUBLE, Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scrabble_engine.tiles import Tile, make_bag


def _agents_sha256() -> str:
    data = (ROOT / "scrabble_engine" / "agents.py").read_bytes()
    return hashlib.sha256(data).hexdigest()


def _git_head() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except OSError:
        return None
    return None


def _empty_bag_above_exact_cap(lexicon) -> Game:
    """Eight combined rack tiles, bag empty — rollout path, not solve_exact."""
    pool = make_bag()

    def take(letter: str) -> Tile:
        for index, tile in enumerate(pool):
            if not tile.is_blank and tile.letter == letter:
                return pool.pop(index)
        raise AssertionError(letter)

    reserved = {(7, 6), (7, 8), (7, 9), (6, 8), (8, 8)}
    game = Game(lexicon, seed=0, endgame_mode=ENDGAME_DOUBLE)
    game.board = Board()
    game.board.place(7, 7, take("A"))
    game.racks[0] = [take("T")]
    game.racks[1] = [take("Q")]
    row = col = 0
    while pool:
        if (row, col) not in reserved and game.board.grid[row][col] is None:
            tile = pool.pop()
            if tile.is_blank:
                tile = Tile("E", True)
            game.board.place(row, col, tile)
        else:
            col += 1
            if col == 15:
                col = 0
                row += 1
    game.bag = []
    moved = 0
    for row in game.board.grid:
        for index, cell in enumerate(row):
            if moved == 6:
                break
            if cell is None or cell.is_blank:
                continue
            if cell.letter == "A" and not cell.is_blank:
                continue
            row[index] = None
            game.racks[0].append(cell)
            moved += 1
        if moved == 6:
            break
    game.board.sync_placed_count()
    game.assert_tile_invariant()
    return game


def profile_one(
    name: str,
    game: Game,
    *,
    seed: int,
    candidates: int,
    trials: int,
    pair_trial_samples: bool = False,
    isolated_trial_sampling: bool = False,
    rollout_depth: int = 1,
    rollout_depth_ms_cap: float = 2500.0,
    candidate_pool: str = "equity",
) -> dict:
    view = game.public_view(0)
    agent = SearchAgent(
        seed=seed,
        candidates=candidates,
        trials=trials,
        pair_trial_samples=pair_trial_samples,
        isolated_trial_sampling=isolated_trial_sampling,
        rollout_depth=rollout_depth,
        rollout_depth_ms_cap=rollout_depth_ms_cap,
        candidate_pool=candidate_pool,
        reply_eval="max_score",
        rollout_utility="legacy",
    )
    chosen = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    wall = stats.wall_seconds
    other = max(0.0, wall - stats.exact_seconds - stats.root_gen_seconds - stats.reply_seconds)
    return {
        "name": name,
        "exact_eligible": public_view_exact_eligible(view),
        "rack_len": len(view.rack),
        "opponent_rack_size": view.opponent_rack_size,
        "bag_count": view.bag_count,
        "root_legal_moves": stats.root_legal_moves,
        "chosen_notation": notation(view.board, chosen),
        "wall_seconds": round(wall, 6),
        "exact_seconds": round(stats.exact_seconds, 6),
        "root_gen_seconds": round(stats.root_gen_seconds, 6),
        "reply_seconds": round(stats.reply_seconds, 6),
        "sampling_seconds": round(stats.sampling_seconds, 6),
        "sample_draws": stats.sample_draws,
        "pair_trial_samples": pair_trial_samples,
        "isolated_trial_sampling": isolated_trial_sampling,
        "rollout_depth": rollout_depth,
        "rollout_depth_ms_cap": rollout_depth_ms_cap,
        "root_generations": stats.root_generations,
        "opponent_reply_max_score_calls": stats.opponent_reply_max_score_calls,
        "opponent_reply_play_generations": stats.opponent_reply_play_generations,
        "our_counter_generations": stats.our_counter_generations,
        "depth2_trials_full": stats.depth2_trials_full,
        "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
        "depth2_cap_hit": stats.depth2_cap_hit,
        "rollout_elapsed_ms": round(stats.rollout_elapsed_ms, 3),
        "other_seconds": round(other, 6),
        "reply_fraction": round(stats.reply_seconds / wall, 4) if wall > 0 else None,
        "opponent_reply_generations": stats.opponent_reply_generations,
        "replies_per_second": stats.replies_per_second(),
        "stats": stats.to_dict(),
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--json-out",
        default=str(AI_VAULT_ROOT / "experiments" / "profile_search_three_positions_2026-10-13_session18.json"),
    )
    parser.add_argument("--pair-trial-samples", action="store_true")
    parser.add_argument("--isolated-trial-sampling", action="store_true")
    parser.add_argument("--rollout-depth", type=int, choices=(1, 2), default=1)
    parser.add_argument("--rollout-depth-ms-cap", type=float, default=2500.0)
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--search-candidate-pool", default="equity")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace an existing --json-out file; default is to refuse",
    )
    args = parser.parse_args()
    out = Path(args.json_out)
    if out.exists() and not args.overwrite:
        print(f"refusing to overwrite {out}; pass --overwrite", file=sys.stderr)
        raise SystemExit(2)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening_path = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    games = {
        "opening_seed7": Game.load(str(opening_path), lexicon),
        "after_one_greedy_opening": build_after_one_greedy_opening(opening_path, lexicon),
        "empty_bag_8_rack_tiles": _empty_bag_above_exact_cap(lexicon),
    }
    seed = 0
    candidates = args.candidates
    trials = args.trials
    # Warm lexicon / trie
    generate_plays(games["opening_seed7"].public_view().board, games["opening_seed7"].public_view().rack, lexicon)

    positions = [
        profile_one(
            name,
            game,
            seed=seed,
            candidates=candidates,
            trials=trials,
            pair_trial_samples=args.pair_trial_samples,
            isolated_trial_sampling=args.isolated_trial_sampling,
            rollout_depth=args.rollout_depth,
            rollout_depth_ms_cap=args.rollout_depth_ms_cap,
            candidate_pool=args.search_candidate_pool,
        )
        for name, game in games.items()
    ]

    report = {
        "git_head": _git_head(),
        "agents_py_sha256": _agents_sha256(),
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
        "scrabble_engine": os.environ.get("SCRABBLE_ENGINE", "rust"),
        "frozen_court": "EX-182" if args.candidates == 12 and args.trials == 8 else None,
        "lexicon": lexicon.name,
        "lexicon_size": len(lexicon),
        "seed": seed,
        "candidates": candidates,
        "trials": trials,
        "search_candidate_pool": args.search_candidate_pool,
        "pair_trial_samples": args.pair_trial_samples,
        "isolated_trial_sampling": args.isolated_trial_sampling,
        "rollout_depth": args.rollout_depth,
        "rollout_depth_ms_cap": args.rollout_depth_ms_cap,
        "positions": positions,
    }
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
