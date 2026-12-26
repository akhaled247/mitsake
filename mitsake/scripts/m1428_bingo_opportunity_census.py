"""Retrospective public-state census of legal bingo availability in M1372."""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.analysis import parse_rack  # noqa: E402
from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL_PATH = EXP / "M1372_main.panel.json"
TURNS_PATH = EXP / "M1372_main.turns.jsonl"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="maximum eligible turns; 0 means all")
    ap.add_argument("--output", default="M1428_results.json")
    args = ap.parse_args()
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    games = {int(g["index"]): g for g in panel["games_detail"]}
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    groups: dict[str, list[dict]] = collections.defaultdict(list)
    eligible_seen = 0
    with TURNS_PATH.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row.get("agent_id") != "search" or not (1 <= row.get("bag_count_before", -1) <= 14):
                continue
            eligible_seen += 1
            view = row["public_view_before"]
            board = Board()
            for r, board_row in enumerate(view["board"]):
                for c, token in enumerate(board_row):
                    if token is not None:
                        face = str(token)
                        is_blank = face.islower()
                        board.place(r, c, Tile(face.upper(), is_blank))
            rack = parse_rack("".join(view["rack"]))
            legal = native_list_plays(board, rack, lex)
            bingoes = [m for m in legal if len(m.placements) == 7]
            chosen = row.get("move_notation", "")
            chosen_moves = [m for m in legal if notation(board, m) == chosen]
            selected_bingo = any(len(m.placements) == 7 for m in chosen_moves)
            g = games[int(row["game_index"])]
            label = "close_loss" if -20 <= g["spread_a"] < 0 else (
                "other_loss" if g["spread_a"] < 0 else "win" if g["spread_a"] > 0 else "draw"
            )
            groups[label].append({
                "available": bool(bingoes),
                "available_count": len(bingoes),
                "chosen_legal": bool(chosen_moves),
                "selected": bool(selected_bingo),
                "game_index": int(row["game_index"]),
            })
            if args.limit and eligible_seen >= args.limit:
                break

    summary = {}
    for label, rows in groups.items():
        n = len(rows)
        avail = sum(x["available"] for x in rows)
        legal_match = sum(x["chosen_legal"] for x in rows)
        selected = sum(x["selected"] for x in rows)
        available_rows = [x for x in rows if x["available"]]
        summary[label] = {
            "turns": n,
            "chosen_move_legal_matches": legal_match,
            "legal_bingo_available_turns": avail,
            "availability_rate": avail / n if n else None,
            "selected_bingo_turns": selected,
            "selected_bingo_rate": selected / n if n else None,
            "selection_given_available": selected / avail if avail else None,
            "mean_legal_bingo_count_when_available": (
                sum(x["available_count"] for x in available_rows) / avail if avail else None
            ),
            "clusters_with_available": len({x["game_index"] for x in available_rows}),
        }
    result = {
        "experiment": "M1428",
        "stage": "public_state_bingo_opportunity_census",
        "source_experiment": "M1372",
        "input_sha256": {
            "panel": hashlib.sha256(PANEL_PATH.read_bytes()).hexdigest(),
            "turns": hashlib.sha256(TURNS_PATH.read_bytes()).hexdigest(),
            "lexicon": hashlib.sha256(lex_path.read_bytes()).hexdigest(),
        },
        "lexicon": "NWL23 local default lexicon",
        "phase": "acting-turn bag count 1..14",
        "limit": args.limit,
        "outcome_use": "descriptive stratification only; no strength inference",
        "groups": summary,
    }
    out = EXP / args.output
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
