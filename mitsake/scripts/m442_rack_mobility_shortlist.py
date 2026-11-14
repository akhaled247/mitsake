"""Evaluate an 8-action rack-mobility shortlist on M441's synthetic fixtures."""
from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.evaluate import equity, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.tiles import Tile
from scripts.m441_rack_mobility_refined import _apply, _rack, _view, fixtures

FULL_BEST = (12138, 22911, 14004, 36353, 16734, 45786)
GREEDY_NEXT = (2159, 2096, 2944, 2882, 3037, 3801)
DRAW = "E?OR"


def main() -> None:
    lexicon = get_cached_lexicon(default_lexicon_path())
    cases = fixtures(lexicon)
    started = time.perf_counter()
    rows = []
    evaluations = 0
    for index, (shape, rack_text, board) in enumerate(cases):
        rack = _rack(rack_text)
        view = _view(board, rack, lexicon)
        root_plays = generate_plays(board, rack, lexicon)
        slate = _rank_search_candidates(root_plays, view, candidates=4,
                                        candidate_pool="equity_score_union")
        options = []
        for move in slate:
            leave = _rack("".join(remaining_letters(rack, move.placements)))
            after = _apply(board, move)
            mobility = len(generate_plays(after, leave, lexicon))
            draw_count = min(7 - len(leave), len(DRAW))
            next_width = len(generate_plays(after, leave + _rack(DRAW[:draw_count]), lexicon))
            options.append((move, mobility, next_width))
        evaluations += len(options)
        best = max(options, key=lambda row: (row[1], equity(board, rack, row[0], lexicon_name=lexicon.name),
                                              row[0].score, tie_key(row[0])))
        rows.append({"shape": shape, "rack_type": "blank" if "?" in rack_text else "no_blank",
                     "shortlist_size": len(slate), "mobility_evaluations": len(options),
                     "full_best_next_slate": FULL_BEST[index], "greedy_next_slate": GREEDY_NEXT[index],
                     "shortlist_next_slate": best[2],
                     "retention_ratio": best[2] / FULL_BEST[index],
                     "strictly_beats_greedy": best[2] > GREEDY_NEXT[index]})
    elapsed = time.perf_counter() - started
    mean_retention = sum(row["retention_ratio"] for row in rows) / len(rows)
    beats = sum(row["strictly_beats_greedy"] for row in rows)
    result = {"experiment_id": "M-442", "status": "SHORTLIST_DIAGNOSTIC_COMPLETE",
              "fixture_count": len(rows), "candidate_evaluations": evaluations,
              "mean_exhaustive_choice_retention": mean_retention,
              "fixtures_strictly_beating_greedy": beats,
              "runtime_seconds": round(elapsed, 3), "decision": {
                  "retention_gate_95_percent": mean_retention >= 0.95,
                  "greedy_gate_4_of_6": beats >= 4,
                  "runtime_gate_60_seconds": elapsed <= 60.0,
                  "pass": mean_retention >= 0.95 and beats >= 4 and elapsed <= 60.0,
              },
              "measurements": rows,
              "analysis_scope": "M441 synthetic fixtures only; no game seeds or historical traces"}
    path = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-442_rack_mobility_shortlist_diagnostic.json"
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "fixtures": len(rows), "evaluations": evaluations,
                      "mean_retention": mean_retention, "beats_greedy": beats,
                      "runtime_seconds": result["runtime_seconds"], "pass": result["decision"]["pass"]}, sort_keys=True))


if __name__ == "__main__":
    main()
