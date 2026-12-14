"""Command-line interface for the local engine."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from . import __version__
from .agents import SearchAgent, make_agent, rust_engine_enabled
from .benchmark import play_series
from .game import Game
from .lexicon import default_lexicon_path, get_cached_lexicon, load_wordlist
from .moves import generate_plays, notation, placements_from_word, pass_move
from .rules import IllegalMove, score_placements
from .tiles import rack_token


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="scrabble", description="Local WESPA-oriented Scrabble engine")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    new_cmd = sub.add_parser("new", help="start a game and save it")
    _add_lexicon(new_cmd)
    new_cmd.add_argument("--seed", type=int, default=0)
    new_cmd.add_argument("--out", required=True)
    new_cmd.add_argument("--endgame", choices=("wespa_double", "transfer"), default="wespa_double")

    show = sub.add_parser("show", help="print the board, racks, and scores")
    _add_game(show)

    rack = sub.add_parser("rack", help="print the side to move and its rack")
    _add_game(rack)

    moves = sub.add_parser("moves", help="list legal plays")
    _add_game(moves)
    moves.add_argument("--limit", type=int, default=30)

    score = sub.add_parser("score", help="score a proposed play without applying it")
    _add_game(score)
    score.add_argument("--at", required=True, help="coordinate such as 8H or H8")
    score.add_argument("--word", required=True, help="full word; lowercase letter is a blank")

    best = sub.add_parser("best", help="ask an agent for its chosen action")
    _add_game(best)
    best.add_argument("--agent", default="heuristic", choices=("random", "uniform", "greedy", "heuristic", "search"))
    best.add_argument("--seed", type=int, default=0)
    best.add_argument("--candidates", type=int, default=6)
    best.add_argument("--trials", type=int, default=4)
    best.add_argument("--decision-budget-ms", type=_decision_budget_ms, default=None,
                      help="opt-in cooperative total search budget in ms (reserves 15 ms for finalization)")

    play = sub.add_parser("play", help="apply a play and save")
    _add_game(play)
    play.add_argument("--at", required=True)
    play.add_argument("--word", required=True)

    exchange = sub.add_parser("exchange", help="exchange tiles and save")
    _add_game(exchange)
    exchange.add_argument("--tiles", required=True, help="letters to exchange; ? is a blank")

    passed = sub.add_parser("pass", help="pass and save")
    _add_game(passed)

    analyze = sub.add_parser("analyze", help="run a budgeted two-ply sample")
    _add_game(analyze)
    analyze.add_argument("--trials", type=int, default=4)
    analyze.add_argument("--candidates", type=int, default=5)
    analyze.add_argument("--seed", type=int, default=0)
    analyze.add_argument("--decision-budget-ms", type=_decision_budget_ms, default=None,
                         help="opt-in cooperative total search budget in ms (reserves 15 ms for finalization)")

    selfplay = sub.add_parser("selfplay", help="play a series and print a summary")
    _add_lexicon(selfplay)
    selfplay.add_argument("--games", type=int, default=1)
    selfplay.add_argument("--seed", type=int, default=0)
    selfplay.add_argument("--agent-a", default="heuristic")
    selfplay.add_argument("--agent-b", default="greedy")
    selfplay.add_argument("--endgame", choices=("wespa_double", "transfer"), default="wespa_double")
    selfplay.add_argument("--show", action="store_true", help="print every move of each game")
    selfplay.add_argument("--json-out", default="")
    selfplay.add_argument("--candidates", type=int, default=4)
    selfplay.add_argument("--trials", type=int, default=3)

    args = parser.parse_args(argv)
    try:
        return _dispatch(args)
    except (IllegalMove, ValueError, FileNotFoundError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


def _add_lexicon(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))


def _decision_budget_ms(value: str) -> float:
    try:
        budget = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("decision budget must be a number greater than 15 ms") from error
    if not math.isfinite(budget) or budget <= 15.0:
        raise argparse.ArgumentTypeError("decision budget must be finite and greater than the 15 ms finalization reserve")
    return budget


def _search_agent(seed: int, candidates: int, trials: int, decision_budget_ms: float | None):
    if decision_budget_ms is None:
        return make_agent("search", seed=seed, candidates=candidates, trials=trials)
    if not rust_engine_enabled():
        raise ValueError("--decision-budget-ms requires SCRABBLE_ENGINE=rust")
    return SearchAgent(seed=seed, candidates=candidates, trials=trials,
                       exact_endgame=True, reply_eval="max_score", rollout_depth=2,
                       rollout_depth_ms_cap=decision_budget_ms,
                       candidate_pool="equity_score_union", depth2_inner_eval="score",
                       depth2_objective="spread", search_depth2_allocator="uniform",
                       total_decision_deadline_ms=decision_budget_ms,
                       search_decision_deadline_reserve_ms=15.0)


def _add_game(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--game", required=True)
    parser.add_argument("--lexicon", default="")


def _dispatch(args: argparse.Namespace) -> int:
    if args.command == "new":
        lexicon = load_wordlist(args.lexicon)
        game = Game.new(lexicon, seed=args.seed, endgame_mode=args.endgame)
        game.save(args.out)
        print(game.status_text())
        print(f"saved {args.out}")
        return 0
    if args.command == "selfplay":
        lexicon = load_wordlist(args.lexicon)
        def _on_game(index: int, game: Game, first_is_a: bool) -> None:
            if not args.show:
                return
            starter = args.agent_a if first_is_a else args.agent_b
            print(f"--- game {index} seed {args.seed + index} starter {starter} ---")
            for event in game.history:
                print(f"P{event['player']} {event['notation']}  total {event['scores']}")
            print(f"end {game.end_reason} scores {game.scores}")
        report = play_series(
            lexicon,
            args.agent_a,
            args.agent_b,
            args.games,
            args.seed,
            endgame_mode=args.endgame,
            candidates=args.candidates,
            trials=args.trials,
            on_game=_on_game,
        )
        print(json.dumps(report, indent=2))
        if args.json_out:
            with open(args.json_out, "w", encoding="utf-8") as handle:
                json.dump(report, handle, indent=2)
        return 0

    game = _load_game(args.game, args.lexicon)
    if args.command == "show":
        print(game.status_text())
        return 0
    if args.command == "rack":
        print(f"P{game.turn} {rack_token(game.racks[game.turn])}")
        return 0
    if args.command == "moves":
        plays = generate_plays(game.board, game.racks[game.turn], game.lexicon)
        print(f"{len(plays)} plays")
        for move in plays[: args.limit]:
            print(notation(game.board, move))
        return 0
    if args.command == "score":
        _print_score(game, args.at, args.word)
        return 0
    if args.command == "best":
        if args.decision_budget_ms is not None and args.agent != "search":
            raise ValueError("--decision-budget-ms requires --agent search")
        agent = (
            _search_agent(args.seed, args.candidates, args.trials, args.decision_budget_ms)
            if args.agent == "search"
            else make_agent(args.agent, seed=args.seed, candidates=args.candidates, trials=args.trials)
        )
        move = agent.choose(game.public_view())
        print(notation(game.board, move))
        return 0
    if args.command == "analyze":
        agent = _search_agent(args.seed, args.candidates, args.trials, args.decision_budget_ms)
        move = agent.choose(game.public_view())
        payload = {
            "agent": "search",
            "candidates": args.candidates,
            "trials": args.trials,
            "seed": args.seed,
            "choice": notation(game.board, move),
            "score": move.score,
            "words": list(move.words),
        }
        if args.decision_budget_ms is not None:
            payload["decision_budget_ms"] = args.decision_budget_ms
            payload["decision_deadline_overrun_ms"] = agent.last_stats.decision_deadline_overrun_ms
        print(json.dumps(payload, indent=2))
        return 0
    if args.command == "play":
        direction, placements = placements_from_word(game.board, args.at, args.word)
        from .moves import Move
        game.apply(Move(kind="play", placements=tuple(placements), direction=direction))
        game.save(args.game)
        print(game.history[-1]["notation"])
        print(game.status_text())
        return 0
    if args.command == "exchange":
        from .moves import Move
        letters = tuple(args.tiles)
        game.apply(Move(kind="exchange", exchange=letters))
        game.save(args.game)
        print(game.history[-1]["notation"])
        return 0
    if args.command == "pass":
        game.apply(pass_move())
        game.save(args.game)
        print("PASS")
        return 0
    raise AssertionError(args.command)


def _print_score(game: Game, at: str, word: str) -> None:
    direction, placements = placements_from_word(game.board, at, word)
    scored = score_placements(game.board, placements, game.lexicon, direction=direction)
    print(
        json.dumps(
            {
                "score": scored.score,
                "words": list(scored.words),
                "main_word": scored.main_word,
                "at": at,
                "direction": scored.direction,
            }
        )
    )


def _load_game(path: str, lexicon_path: str) -> Game:
    if lexicon_path:
        return Game.load(path, get_cached_lexicon(lexicon_path))
    data = json.loads(open(path, encoding="utf-8").read())
    if data.get("lexicon_path"):
        try:
            resolved = str(Path(data["lexicon_path"]).resolve())
            return Game.load(path, get_cached_lexicon(resolved))
        except FileNotFoundError:
            if "words" not in data:
                raise
    return Game.load(path)

