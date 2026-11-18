"""Capture a legal exact-eligible state and verify its public rack information."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.endgame import (
    EXACT_ENDGAME_TILE_THRESHOLD,
    game_from_public_view,
    public_view_exact_eligible,
    solve_exact,
)
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

SEED = 61810001
WALL_CAP_SECONDS = 180.0


def board_key(board):
    return tuple(
        tuple(None if tile is None else tile.token() for tile in row)
        for row in board.grid
    )


class CaptureExactEligible:
    def __init__(self, game: Game, started: float):
        self.game = game
        self.started = started
        self.greedy = GreedyAgent()
        self.captured = None

    def choose(self, view):
        if time.perf_counter() - self.started > WALL_CAP_SECONDS:
            raise TimeoutError("M618 self-play collection exceeded wall cap")
        game = self.game
        if (
            self.captured is None
            and not game.over
            and not game.bag
            and len(game.racks[0]) + len(game.racks[1]) <= EXACT_ENDGAME_TILE_THRESHOLD
            and public_view_exact_eligible(view, EXACT_ENDGAME_TILE_THRESHOLD)
        ):
            game.assert_tile_invariant()
            rebuilt = game_from_public_view(view)
            rebuilt.assert_tile_invariant()
            original_racks = [
                sorted(tile.token() for tile in rack) for rack in game.racks
            ]
            rebuilt_racks = [
                sorted(tile.token() for tile in rack) for rack in rebuilt.racks
            ]
            unseen = Counter(view.unseen)
            opponent = 1 - view.player
            actual_opponent = Counter(tile.token() for tile in game.racks[opponent])
            legal_plays = generate_plays(view.board, view.rack, view.lexicon)
            self.captured = {
                "seed": SEED,
                "turn_index": len(game.history),
                "player": view.player,
                "bag_count": view.bag_count,
                "rack_sizes": [len(rack) for rack in game.racks],
                "rack_total": sum(map(len, game.racks)),
                "scores": list(game.scores),
                "consecutive_zeros": game.consecutive_zeros,
                "unseen_tile_count": sum(unseen.values()),
                "unseen_equals_opponent_rack": unseen == actual_opponent,
                "feasible_opponent_rack_multisets": 1 if unseen == actual_opponent else 0,
                "original_racks": original_racks,
                "reconstructed_racks": rebuilt_racks,
                "board_equal": board_key(game.board) == board_key(rebuilt.board),
                "scores_equal": game.scores == rebuilt.scores,
                "turn_equal": game.turn == rebuilt.turn,
                "legal_root_plays": len(legal_plays),
                "state": game.to_dict(),
                "view_exact_eligible": True,
            }
            if (
                not self.captured["unseen_equals_opponent_rack"]
                or original_racks != rebuilt_racks
                or not self.captured["board_equal"]
                or not self.captured["scores_equal"]
                or not self.captured["turn_equal"]
            ):
                raise AssertionError("public reconstruction failed against legal game")
        return self.greedy.choose(view)


def main():
    started = time.perf_counter()
    lex_path = Path(default_lexicon_path()).resolve()
    lex = get_cached_lexicon(str(lex_path))
    game = Game.new(lex, seed=SEED)
    agents = [CaptureExactEligible(game, started), CaptureExactEligible(game, started)]
    play_match(game, lambda player: agents[player], max_turns=120)
    captured = next((agent.captured for agent in agents if agent.captured), None)
    if captured is None:
        raise RuntimeError("fixed seed had no eligible exact-endgame decision")
    if time.perf_counter() - started > WALL_CAP_SECONDS:
        raise TimeoutError("M618 wall cap exceeded")

    # The captured complete legal state is used only for the independent solver;
    # the public reconstruction was compared against it before capture.
    state = captured.pop("state")
    exact_game = Game.from_dict(state, lex)
    exact_started = time.perf_counter()
    exact = solve_exact(exact_game)
    captured["exact_score_diff_for_root"] = exact.score_diff
    captured["exact_move"] = (
        None if exact.move is None else (exact.move.kind if exact.move.kind != "play" else exact.move.main_word)
    )
    captured["exact_nodes"] = exact.nodes
    captured["exact_elapsed_seconds"] = time.perf_counter() - exact_started
    captured["status"] = "PASS" if captured["feasible_opponent_rack_multisets"] == 1 else "FAIL"
    captured["total_elapsed_seconds"] = time.perf_counter() - started
    captured["lexicon"] = lex.name
    captured["lexicon_path"] = str(lex_path)
    print(json.dumps(captured, sort_keys=True, indent=2))
    if captured["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
