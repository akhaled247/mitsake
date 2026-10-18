"""Fixed-position benchmarks for greedy vs search."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

from .agents import GreedyAgent, SearchAgent
from .evaluate import equity, leave_value, remaining_letters
from .game import Game
from .lexicon import Lexicon, get_cached_lexicon
from .moves import generate_plays, notation


@dataclass
class PositionBench:
    name: str
    game_path: str | None
    game: Game | None = None
    player: int = 0


def _load_position(spec: PositionBench, lexicon: Lexicon) -> Game:
    if spec.game is not None:
        return spec.game
    if spec.game_path:
        return Game.load(spec.game_path, lexicon)
    raise ValueError(spec.name)


def benchmark_position(
    spec: PositionBench,
    lexicon: Lexicon,
    *,
    seed: int = 0,
    candidates: int = 5,
    trials: int = 4,
) -> dict:
    game = _load_position(spec, lexicon)
    view = game.public_view(spec.player)
    greedy_started = time.perf_counter()
    greedy_move = GreedyAgent().choose(view)
    greedy_wall = time.perf_counter() - greedy_started
    root_plays = generate_plays(view.board, view.rack, view.lexicon)
    search = SearchAgent(seed=seed, candidates=candidates, trials=trials)
    search_started = time.perf_counter()
    search_move = search.choose(view)
    search_wall = time.perf_counter() - search_started
    stats = search.last_stats
    greedy_leave = (
        leave_value(remaining_letters(view.rack, greedy_move.placements))
        if greedy_move.kind == "play"
        else None
    )
    search_leave = (
        leave_value(remaining_letters(view.rack, search_move.placements))
        if search_move.kind == "play"
        else None
    )
    greedy_equity = (
        equity(view.board, view.rack, greedy_move) if greedy_move.kind == "play" else None
    )
    search_equity = (
        equity(view.board, view.rack, search_move) if search_move.kind == "play" else None
    )
    same_word = (
        greedy_move.main_word == search_move.main_word
        if greedy_move.kind == "play" and search_move.kind == "play"
        else False
    )
    return {
        "name": spec.name,
        "player": spec.player,
        "seed": seed,
        "candidates": candidates,
        "trials": trials,
        "root_legal_moves": len(root_plays),
        "greedy": {
            "notation": notation(view.board, greedy_move),
            "score": greedy_move.score,
            "leave": greedy_leave,
            "equity": greedy_equity,
            "wall_seconds": round(greedy_wall, 6),
        },
        "search": {
            "notation": notation(view.board, search_move),
            "score": search_move.score,
            "leave": search_leave,
            "equity": search_equity,
            "wall_seconds": round(search_wall, 6),
            "stats": stats.to_dict() if stats else None,
        },
        "same_main_word": same_word,
        "score_delta_search_minus_greedy": (
            search_move.score - greedy_move.score
            if greedy_move.kind == "play" and search_move.kind == "play"
            else None
        ),
    }


def build_after_one_greedy_opening(opening_path: str | Path, lexicon: Lexicon) -> Game:
    """Opening after one greedy ply — many legal replies, busier than an empty board."""
    game = Game.load(str(opening_path), lexicon)
    move = GreedyAgent().choose(game.public_view())
    game.apply(move)
    return game


def run_suite(
    lexicon_path: str | Path,
    *,
    opening_json: str | Path,
    seed: int = 0,
    candidates: int = 5,
    trials: int = 4,
) -> dict:
    resolved = str(Path(lexicon_path).resolve())
    lexicon = get_cached_lexicon(resolved)
    opening = str(opening_json)
    specs = [
        PositionBench("opening_seed7", opening),
        PositionBench(
            "after_one_greedy_opening",
            None,
            game=build_after_one_greedy_opening(opening, lexicon),
        ),
    ]
    results = [
        benchmark_position(spec, lexicon, seed=seed, candidates=candidates, trials=trials)
        for spec in specs
    ]
    return {
        "lexicon": lexicon.name,
        "lexicon_size": len(lexicon),
        "seed": seed,
        "candidates": candidates,
        "trials": trials,
        "positions": results,
        "budget_note": (
            f"At {candidates} candidates × {trials} trials, each search decision runs "
            f"{candidates * trials} opponent move generations per decision."
        ),
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Greedy vs search position benchmark")
    parser.add_argument("--lexicon", default="lexicons/nwl23.txt")
    parser.add_argument("--opening", default="AI_Vault/experiments/sample_opening.json")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--candidates", type=int, default=5)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--json-out", default="")
    args = parser.parse_args()
    report = run_suite(
        args.lexicon,
        opening_json=args.opening,
        seed=args.seed,
        candidates=args.candidates,
        trials=args.trials,
    )
    text = json.dumps(report, indent=2)
    print(text)
    if args.json_out:
        Path(args.json_out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
