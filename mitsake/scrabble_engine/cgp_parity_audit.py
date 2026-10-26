"""EX-147: static CGP parity — mitsake movegen/equity vs Macondo gen on NWL23 snapshots."""

from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .agents import SearchAgent, _rank_search_candidates
from .evaluate import equity
from .game import Game, play_match
from .lexicon import Lexicon
from .macondo_cgp import game_to_cgp
from .macondo_client import macondo_gen_from_cgp
from .macondo_match import _MacondoAgent, _search_agent
from .macondo_move import parse_macondo_play_line
from .macondo_opponents import (
    CGP_BOT_ORACLE,
    MacondoOpponentSpec,
    cgp_bot_helper_path,
    get_macondo_opponent,
    require_cgp_bot_helper,
)
from .moves import generate_plays, notation
from .repo_layout import ENGINE_ROOT
from .rules import IllegalMove


@dataclass
class PositionAudit:
    seed: int
    turn_index: int
    our_move_count: int
    macondo_gen_count: int
    top_equity_matches_macondo_rank1: bool
    macondo_rank1_legal: bool
    top_equity_score: float
    macondo_rank1_score: int | None
    equity_delta_top_vs_mac_rank1: float | None
    our_top_notation: str | None
    macondo_rank1_line: str | None
    error: str | None = None

    @property
    def passed(self) -> bool:
        if self.error:
            return False
        if not self.macondo_rank1_legal:
            return False
        if self.our_move_count < self.macondo_gen_count:
            return False
        if self.top_equity_matches_macondo_rank1:
            return True
        # Equal-equity placement ties (same score + ~0 equity delta) are L1-consistent.
        if self.equity_delta_top_vs_mac_rank1 is not None and abs(self.equity_delta_top_vs_mac_rank1) < 1e-3:
            return True
        return False


def audit_public_view(view, macondo_plays: list[str]) -> dict[str, Any]:
    """Compare our static layer to Macondo gen rank-1 on one public view."""
    board, rack, lexicon = view.board, view.rack, view.lexicon
    lex_name = lexicon.name
    plays = generate_plays(board, rack, lexicon)
    ranked = _rank_search_candidates(plays, view, candidates=1, candidate_pool="equity")
    top = ranked[0] if ranked else None
    mac_line = macondo_plays[0] if macondo_plays else None
    mac_legal = False
    mac_score: int | None = None
    matches = False
    eq_delta: float | None = None
    if top and mac_line:
        try:
            mac_move = parse_macondo_play_line(board, mac_line, lexicon)
            mac_legal = True
            mac_score = mac_move.score
            matches = top.placement_key() == mac_move.placement_key()
            if mac_move.kind == "play" and top.kind == "play":
                eq_delta = equity(board, rack, top, lexicon_name=lex_name) - equity(
                    board, rack, mac_move, lexicon_name=lex_name
                )
        except IllegalMove:
            mac_legal = False
    return {
        "our_move_count": len(plays),
        "macondo_gen_count": len(macondo_plays),
        "top_equity_matches_macondo_rank1": matches,
        "macondo_rank1_legal": mac_legal,
        "top_equity_score": equity(board, rack, top, lexicon_name=lex_name) if top and top.kind == "play" else None,
        "macondo_rank1_score": mac_score,
        "equity_delta_top_vs_mac_rank1": eq_delta,
        "our_top_notation": notation(board, top) if top else None,
        "macondo_rank1_line": mac_line,
    }


def audit_from_game(
    game: Game,
    *,
    on_turn: int,
    seed: int,
    turn_index: int,
    lexicon: Lexicon,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path,
    gen_limit: int = 30,
) -> PositionAudit:
    cgp = game_to_cgp(game, on_turn=on_turn)
    try:
        macondo_plays = macondo_gen_from_cgp(
            cgp,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
            gen_limit=gen_limit,
        )
    except Exception as exc:  # noqa: BLE001 — audit records subprocess failures
        return PositionAudit(
            seed=seed,
            turn_index=turn_index,
            our_move_count=0,
            macondo_gen_count=0,
            top_equity_matches_macondo_rank1=False,
            macondo_rank1_legal=False,
            top_equity_score=0.0,
            macondo_rank1_score=None,
            equity_delta_top_vs_mac_rank1=None,
            our_top_notation=None,
            macondo_rank1_line=None,
            error=str(exc),
        )

    view = game.public_view(player=on_turn)
    summary = audit_public_view(view, macondo_plays)
    return PositionAudit(
        seed=seed,
        turn_index=turn_index,
        our_move_count=summary["our_move_count"],
        macondo_gen_count=summary["macondo_gen_count"],
        top_equity_matches_macondo_rank1=summary["top_equity_matches_macondo_rank1"],
        macondo_rank1_legal=summary["macondo_rank1_legal"],
        top_equity_score=float(summary["top_equity_score"] or 0.0),
        macondo_rank1_score=summary["macondo_rank1_score"],
        equity_delta_top_vs_mac_rank1=summary["equity_delta_top_vs_mac_rank1"],
        our_top_notation=summary["our_top_notation"],
        macondo_rank1_line=summary["macondo_rank1_line"],
    )


def loss_seeds_from_panel_json(path: Path, *, max_games: int | None = None) -> list[int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    seeds: list[int] = []
    for row in data.get("games_detail", []):
        spread = row.get("spread_a")
        if spread is None:
            spread = row.get("spread_search")
        if spread is not None and float(spread) < 0:
            seeds.append(int(row["seed"]))
        if max_games is not None and len(seeds) >= max_games:
            break
    return seeds


def harvest_search_turns(
    lexicon: Lexicon,
    game_seed: int,
    *,
    game_index: int,
    opponent_spec: MacondoOpponentSpec,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    cgp_bot_exe: Path | None,
    max_positions: int = 10,
    max_turns: int = 80,
    search: SearchAgent | None = None,
) -> list[tuple[Game, int, int]]:
    """Replay; return (frozen game copy, search seat, turn_index) before each search move."""
    game = Game.new(lexicon, seed=game_seed)
    search_seat = 0 if game_index % 2 == 0 else 1
    if search is None:
        search = _search_agent(game_seed, equity_lead_floor=1e9)
    captures: list[tuple[Game, int, int]] = []
    turn_index = 0

    class _CaptureSearch:
        def __init__(self, inner: SearchAgent) -> None:
            self._inner = inner

        def choose(self, view):  # noqa: ANN001
            nonlocal turn_index
            if len(captures) < max_positions:
                captures.append((copy.deepcopy(game), search_seat, turn_index))
            turn_index += 1
            return self._inner.choose(view)

    wrapped = _CaptureSearch(search)

    def agent_for_turn(player: int):
        if player == search_seat:
            return wrapped
        return _MacondoAgent(
            game,
            spec=opponent_spec,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
            cgp_bot_exe=cgp_bot_exe,
        )

    play_match(game, agent_for_turn, max_turns=max_turns)
    return captures


def summarize_audits(rows: list[PositionAudit]) -> dict[str, Any]:
    total = len(rows)
    passed = sum(1 for row in rows if row.passed)
    errors = sum(1 for row in rows if row.error)
    count_fail = sum(1 for row in rows if not row.error and row.our_move_count < row.macondo_gen_count)
    rank_fail = sum(
        1
        for row in rows
        if not row.error and row.macondo_rank1_legal and not row.top_equity_matches_macondo_rank1
    )
    return {
        "total": total,
        "passed": passed,
        "pass_rate": passed / total if total else 0.0,
        "errors": errors,
        "move_count_failures": count_fail,
        "top_equity_rank_failures": rank_fail,
    }


def write_audit_json(path: Path, rows: list[PositionAudit], meta: dict[str, Any]) -> None:
    payload = {
        "meta": meta,
        "summary": summarize_audits(rows),
        "positions": [asdict(row) for row in rows],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def default_macondo_paths(repo_root: Path) -> tuple[Path, Path, Path]:
    macondo_dir = repo_root / ".tools" / "macondo-v0.13.8"
    exe = macondo_dir / "macondo.exe"
    lua = (ENGINE_ROOT / "macondo_lua" / "cgp_gen_from_cgp.lua").resolve()
    return exe, macondo_dir, lua


def level5_opponent_setup(macondo_dir: Path) -> tuple[MacondoOpponentSpec, Path | None, Path | None]:
    spec = get_macondo_opponent("macondo-level5-prob")
    lua = None
    cgp_bot = None
    if spec.oracle == CGP_BOT_ORACLE:
        cgp_bot = require_cgp_bot_helper(macondo_dir)
    else:
        cgp_bot = cgp_bot_helper_path(macondo_dir)
    return spec, lua, cgp_bot


def simming_opponent_setup(macondo_dir: Path) -> tuple[MacondoOpponentSpec, Path | None, Path | None]:
    spec = get_macondo_opponent("macondo-simming")
    lua = None
    cgp_bot = None
    if spec.oracle == CGP_BOT_ORACLE:
        cgp_bot = require_cgp_bot_helper(macondo_dir)
    else:
        cgp_bot = cgp_bot_helper_path(macondo_dir)
    return spec, lua, cgp_bot


def ex182_search_agent(game_seed: int) -> SearchAgent:
    """Frozen EX-182 court for simming replays (rust-eligible kwargs; L1 audit is static-only)."""
    return SearchAgent(
        seed=game_seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        rollout_utility="legacy",
    )
