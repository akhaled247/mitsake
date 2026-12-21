"""Separate rack-intrinsic bingoability from board-enabled bingo opportunity."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1130_rack_vs_board_bingo_results.json"


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    groups: dict[str, Counter] = {k: Counter() for k in ("win", "loss", "draw")}
    started = time.perf_counter()
    processed = 0
    for cluster in range(1, 41):
        pair = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in pair["games"]:
            spread = float(game["game_summary"]["mitsake_spread"])
            outcome = "win" if spread > 0 else "draw" if spread == 0 else "loss"
            pending = None
            for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines():
                event = json.loads(line)
                if event.get("event") == "decision_start":
                    pending = event
                elif event.get("event") == "decision_complete" and pending:
                    if event.get("engine") != "Mitsake":
                        continue
                    view = parse_view(pending["view"], lex)
                    actual = any(len(m.placements) == 7 for m in generate_plays(view.board, view.rack, lex))
                    rack_only = any(len(m.placements) == 7 for m in generate_plays(Board(), view.rack, lex))
                    c = groups[outcome]
                    c["positions"] += 1
                    c["actual_board_bingo_opportunity"] += actual
                    c["rack_intrinsic_bingoability"] += rack_only
                    c["rack_possible_but_board_blocked"] += rack_only and not actual
                    c["board_opportunity_without_rack_bingo"] += actual and not rack_only
                    processed += 1
                    if processed % 100 == 0:
                        print(f"positions={processed} elapsed={time.perf_counter()-started:.1f}s", flush=True)
                    pending = None
    report = {"experiment":"M1130", "status":"RETROSPECTIVE_DESCRIPTIVE_ONLY",
              "arm":"M1126_depth2", "runtime_seconds":time.perf_counter()-started,
              "by_game_result":{}}
    for outcome, c in groups.items():
        n = max(1, c["positions"])
        report["by_game_result"][outcome] = {**dict(c),
            "actual_opportunity_rate": c["actual_board_bingo_opportunity"] / n,
            "rack_intrinsic_rate": c["rack_intrinsic_bingoability"] / n,
            "board_block_rate_given_rack_bingo": c["rack_possible_but_board_blocked"] / max(1, c["rack_intrinsic_bingoability"]),
            "board_enables_bingo_rate_given_no_rack_bingo": c["board_opportunity_without_rack_bingo"] / max(1, c["positions"]-c["rack_intrinsic_bingoability"])}
    report["limitations"] = ["retrospective outcome split is confounded", "empty-board rack bingoability is a proxy and ignores strategic value"]
    OUT.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
