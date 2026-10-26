"""A-6: HASTY helper vs Lua parity; NO_LEAVE must differ from HASTY on ≥1 CGP."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import macondo_bot_play, macondo_hasty_play
from scrabble_engine.macondo_opponents import require_cgp_bot_helper
from scrabble_engine.moves import pass_move

DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"
SMOKE_SEEDS = (20261701, 20261702, 20261703)


def _sample_cgps(seed: int, *, macondo_turn_cap: int = 12) -> list[str]:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=seed)
    search = SearchAgent(seed=seed, candidates=6, trials=4, reject_score_sacrifice_override=True)
    cgps: list[str] = []
    macondo_turns = 0

    def agent_for_turn(player: int):
        nonlocal macondo_turns
        if player == 0:
            return search
        if macondo_turns >= macondo_turn_cap:

            class _PassAgent:
                def choose(self, view):  # noqa: ANN001
                    return pass_move()

            return _PassAgent()
        macondo_turns += 1
        cgps.append(game_to_cgp(game, on_turn=player))

        class _PassAgent:
            def choose(self, view):  # noqa: ANN001
                return pass_move()

        return _PassAgent()

    play_match(game, agent_for_turn, max_turns=40)
    return cgps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--seed", type=int, action="append", dest="seeds")
    args = parser.parse_args(argv)

    macondo_dir = args.macondo_dir
    exe = macondo_dir / "macondo.exe"
    lua = ROOT / "macondo_lua" / "cgp_hasty_move.lua"
    if not exe.is_file():
        print(f"missing {exe}", file=sys.stderr)
        return 2
    if not lua.is_file():
        print(f"missing {lua}", file=sys.stderr)
        return 2
    try:
        bot_exe = require_cgp_bot_helper(macondo_dir)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    seeds = tuple(args.seeds) if args.seeds else SMOKE_SEEDS
    bestplay_hasty_mismatch = 0
    no_leave_vs_lua = 0
    checked = 0

    for seed in seeds:
        for cgp in _sample_cgps(seed):
            lua_plays = macondo_hasty_play(
                cgp, macondo_exe=exe, macondo_cwd=macondo_dir, lua_script=lua, timeout=60.0
            )
            hasty_helper = macondo_bot_play(
                cgp,
                bot_code="HASTY_BOT",
                cgp_bot_exe=bot_exe,
                macondo_data_dir=macondo_dir,
                timeout=60.0,
            )
            no_leave = macondo_bot_play(
                cgp,
                bot_code="NO_LEAVE_BOT",
                cgp_bot_exe=bot_exe,
                macondo_data_dir=macondo_dir,
                timeout=60.0,
            )
            checked += 1
            if lua_plays[0] != hasty_helper[0]:
                bestplay_hasty_mismatch += 1
            if lua_plays[0] != no_leave[0]:
                no_leave_vs_lua += 1
                print(f"seed={seed} NO_LEAVE vs Lua HASTY lua={lua_plays[0]!r} no_leave={no_leave[0]!r}")

    print(
        f"checked={checked} bestplay_hasty_mismatch={bestplay_hasty_mismatch} "
        f"no_leave_vs_lua={no_leave_vs_lua} seeds={list(seeds)}"
    )
    if no_leave_vs_lua < 1:
        print("NO_LEAVE_BOT never differed from Lua HASTY gen#1 on sampled CGPs", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
