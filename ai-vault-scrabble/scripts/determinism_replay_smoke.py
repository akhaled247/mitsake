"""M-147: dual replay same seed/court; report score and move-path divergence."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.cgp_parity_audit import default_macondo_paths, simming_opponent_setup
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import _MacondoAgent
from scrabble_engine.cgp_parity_audit import ex182_search_agent


def _replay_once(
    lexicon,
    seed: int,
    game_index: int,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script,
    cgp_bot,
    opponent_spec,
) -> dict:
    game = Game.new(lexicon, seed=seed)
    search_seat = 0 if game_index % 2 == 0 else 1
    agent = ex182_search_agent(seed)
    search_moves: list[str] = []

    class _Wrap:
        def choose(self, view):
            move = agent.choose(view)
            from scrabble_engine.moves import notation

            search_moves.append(notation(view.board, move))
            return move

    wrapped = _Wrap()

    def agent_for_turn(player: int):
        if player == search_seat:
            return wrapped
        return _MacondoAgent(
            game,
            spec=opponent_spec,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
            cgp_bot_exe=cgp_bot,
        )

    play_match(game, agent_for_turn, max_turns=120)
    score_search = game.scores[search_seat]
    score_opp = game.scores[1 - search_seat]
    return {
        "spread_search": score_search - score_opp,
        "scores": list(game.scores),
        "search_moves": search_moves,
        "turns": len(game.history),
        "end_reason": game.end_reason,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20263571)
    parser.add_argument("--game-index", type=int, default=0)
    args = parser.parse_args(argv)

    macondo_exe, macondo_cwd, _ = default_macondo_paths(REPO)
    if not macondo_exe.is_file():
        print(f"missing {macondo_exe}", file=sys.stderr)
        return 2
    spec, lua, cgp_bot = simming_opponent_setup(macondo_cwd)
    lex = get_cached_lexicon(str(default_lexicon_path()))

    a = _replay_once(
        lex, args.seed, args.game_index, macondo_exe, macondo_cwd, lua, cgp_bot, spec
    )
    b = _replay_once(
        lex, args.seed, args.game_index, macondo_exe, macondo_cwd, lua, cgp_bot, spec
    )
    spread_match = a["spread_search"] == b["spread_search"]
    moves_match = a["search_moves"] == b["search_moves"]
    report = {
        "seed": args.seed,
        "game_index": args.game_index,
        "court": "EX-182",
        "run_a": a,
        "run_b": b,
        "spread_match": spread_match,
        "search_moves_match": moves_match,
        "pass": spread_match and moves_match,
    }
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
