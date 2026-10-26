"""Measure Macondo rank-1 apply rate on CGP snapshots (EX-043 compatibility gate)."""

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
from scrabble_engine.macondo_client import macondo_hasty_play
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.rules import IllegalMove

DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"


class _CompatMacondo:
    def __init__(self, game: Game, *, exe: Path, cwd: Path, lua: Path, stats: dict) -> None:
        self._game = game
        self._exe = exe
        self._cwd = cwd
        self._lua = lua
        self._stats = stats

    def choose(self, view):  # noqa: ANN001
        del view
        cgp = game_to_cgp(self._game, on_turn=self._game.turn)
        candidates = macondo_hasty_play(
            cgp, macondo_exe=self._exe, macondo_cwd=self._cwd, lua_script=self._lua
        )
        for play_line in candidates:
            try:
                move = parse_macondo_play_line(self._game.board, play_line, self._game.lexicon)
                self._stats["rank1_ok"] += 1
                return move
            except IllegalMove:
                self._stats["fallback"] += 1
                continue
        self._stats["all_failed"] += 1
        from scrabble_engine.moves import pass_move

        return pass_move()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261701)
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--min-rank1-rate", type=float, default=0.95)
    args = parser.parse_args(argv)

    root = args.macondo_dir
    exe, lua = root / "macondo.exe", root / "scripts/lua/cgp_hasty_move.lua"
    if not exe.is_file():
        print(f"missing {exe}", file=sys.stderr)
        return 2

    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=args.seed)
    search = SearchAgent(seed=args.seed, candidates=6, trials=4, reject_score_sacrifice_override=True)
    stats = {"rank1_ok": 0, "fallback": 0, "all_failed": 0, "macondo_turns": 0}

    def agent_for_turn(player: int):
        if player == 0:
            return search
        stats["macondo_turns"] += 1
        return _CompatMacondo(game, exe=exe, cwd=root, lua=lua, stats=stats)

    play_match(game, agent_for_turn, max_turns=80)
    turns = stats["macondo_turns"]
    rate = stats["rank1_ok"] / turns if turns else 0.0
    print(
        f"seed={args.seed} macondo_turns={turns} rank1_ok={stats['rank1_ok']} "
        f"fallback={stats['fallback']} all_failed={stats['all_failed']} rank1_rate={rate:.3f}"
    )
    if turns and rate < args.min_rank1_rate:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
