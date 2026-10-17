"""Play full games: champion SearchAgent vs Macondo HASTY on our RNG contract."""

from __future__ import annotations

import time
from pathlib import Path

from .agents import SearchAgent
from .game import Game, play_match
from .lexicon import Lexicon
from .macondo_cgp import game_to_cgp
from .macondo_client import macondo_hasty_play
from .macondo_move import parse_macondo_play_line
from .moves import pass_move
from .rules import IllegalMove


def _search_agent(game_seed: int) -> SearchAgent:
    return SearchAgent(
        seed=game_seed,
        candidates=6,
        trials=4,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=1,
        reject_score_sacrifice_override=True,
    )


def play_search_vs_macondo(
    lexicon: Lexicon,
    game_seed: int,
    *,
    game_index: int,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path,
    max_turns: int = 120,
) -> dict:
    """Search sits on even ``game_index`` (match_eval seat rule)."""
    game = Game.new(lexicon, seed=game_seed)
    search_seat = 0 if game_index % 2 == 0 else 1
    macondo_seat = 1 - search_seat
    search = _search_agent(game_seed)
    started = time.perf_counter()

    def agent_for_turn(player: int):
        if player == search_seat:
            return search
        return _MacondoAgent(
            game,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
        )

    play_match(game, agent_for_turn, max_turns=max_turns)
    elapsed = time.perf_counter() - started
    score_search = game.scores[search_seat]
    score_macondo = game.scores[macondo_seat]
    return {
        "seed": game_seed,
        "score_search": score_search,
        "score_opponent": score_macondo,
        "spread_search": score_search - score_macondo,
        "end_reason": game.end_reason,
        "truncated": game.end_reason == "turn_limit",
        "wall_seconds": elapsed,
        "source": "macondo-hasty-gen1",
        "lexicon_label": lexicon.name,
        "search_seat": search_seat,
    }


class _MacondoAgent:
    def __init__(
        self,
        game: Game,
        *,
        macondo_exe: Path,
        macondo_cwd: Path,
        lua_script: Path,
    ) -> None:
        self._game = game
        self._macondo_exe = macondo_exe
        self._macondo_cwd = macondo_cwd
        self._lua_script = lua_script

    def choose(self, view):  # noqa: ANN001 - agent protocol
        del view
        player = self._game.turn
        cgp = game_to_cgp(self._game, on_turn=player)
        candidates = macondo_hasty_play(
            cgp,
            macondo_exe=self._macondo_exe,
            macondo_cwd=self._macondo_cwd,
            lua_script=self._lua_script,
        )
        for play_line in candidates:
            try:
                return parse_macondo_play_line(self._game.board, play_line, self._game.lexicon)
            except IllegalMove:
                continue
        return pass_move()
