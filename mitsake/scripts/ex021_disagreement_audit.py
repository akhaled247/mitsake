"""EX-021: heuristic move vs equity rank vs search choice. Not a strength match."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import HeuristicAgent, SearchAgent
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import ENDGAME_DOUBLE, TURN_GUARD, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation


def _equity_ranked(view):
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = sorted(
        plays,
        key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
        reverse=True,
    )
    return ranked


def _search_move(view, seed: int):
    agent = SearchAgent(seed=seed, candidates=6, trials=4, exact_endgame=True)
    move = agent.choose(view)
    stats = agent.last_stats
    exact = bool(stats and stats.simulations == 0 and stats.exact_seconds > 0)
    return move, exact


def audit_game(lexicon, game_seed: int, search_starts: bool) -> dict:
    game = Game.new(lexicon, seed=game_seed, endgame_mode=ENDGAME_DOUBLE)
    heuristic = HeuristicAgent()
    playing_search = SearchAgent(seed=game_seed, candidates=6, trials=4, exact_endgame=True)
    rows = []
    ply = 0
    while game.end_reason is None and ply < TURN_GUARD:
        view = game.public_view()
        search_to_move = (game.turn == 0) if search_starts else (game.turn == 1)
        ranked = _equity_ranked(view)
        heuristic_move = heuristic.choose(view)
        if not ranked:
            game.apply(heuristic_move if not search_to_move else playing_search.choose(view))
            ply += 1
            continue
        top = ranked[0]
        top6 = {notation(view.board, move) for move in ranked[:6]}
        h_note = notation(view.board, heuristic_move)
        if search_to_move:
            search_move = playing_search.choose(view)
            stats = playing_search.last_stats
            exact = bool(stats and stats.simulations == 0 and stats.exact_seconds > 0)
            applied = search_move
        else:
            search_move, exact = _search_move(view, game_seed * 1000 + ply)
            applied = heuristic_move
        s_note = notation(view.board, search_move)
        e_note = notation(view.board, top)
        rows.append(
            {
                "ply": ply,
                "search_to_move": search_to_move,
                "exact": exact,
                "agree": s_note == h_note,
                "override": (not exact) and s_note != e_note,
                "outside_top6": h_note not in top6,
                "search": s_note,
                "heuristic": h_note,
                "equity1": e_note,
            }
        )
        game.apply(applied)
        ply += 1
    return {"seed": game_seed, "search_starts": search_starts, "end_reason": game.end_reason, "rows": rows}


def summarize(games: list[dict]) -> dict:
    rows = [row for game in games for row in game["rows"]]
    rollout = [row for row in rows if not row["exact"]]
    overrides = sum(1 for row in rollout if row["override"])
    outside = sum(1 for row in rows if row["outside_top6"])
    agree = sum(1 for row in rows if row["agree"])
    n = len(rows)
    r = len(rollout)
    summary = {
        "decisions": n,
        "rollout_decisions": r,
        "exact_decisions": n - r,
        "O": (overrides / r) if r else None,
        "C": (outside / n) if n else None,
        "A": (agree / n) if n else None,
        "overrides": overrides,
        "outside_top6": outside,
        "agree": agree,
    }
    o = summary["O"] or 0.0
    c = summary["C"] or 0.0
    a = summary["A"] or 0.0
    if o >= 0.20:
        branch = 1
    elif c >= 0.10:
        branch = 2
    elif a >= 0.85:
        branch = 3
    elif o >= c:
        branch = 1
    else:
        branch = 2
    summary["branch"] = branch
    return summary


def main() -> None:
    out = AI_VAULT_ROOT / "experiments" / "EX-021_disagreement_audit_2026-10-13.json"
    if out.exists():
        print(f"refusing to overwrite {out}", file=sys.stderr)
        raise SystemExit(2)
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    seed = 20261120
    games = [audit_game(lexicon, seed + index, search_starts=(index % 2 == 0)) for index in range(4)]
    report = {
        "seed": seed,
        "games": 4,
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
        "summary": summarize(games),
        "game_rows": games,
    }
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
