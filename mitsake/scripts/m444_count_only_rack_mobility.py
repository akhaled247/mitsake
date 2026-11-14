"""Test exact Rust move counts as a low-cost rack-mobility signal on M441 fixtures."""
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
from scrabble_engine.native_bridge import native_list_plays, native_max_play_score
from scripts.m441_rack_mobility_refined import _apply, _rack, _view, fixtures

FULL_BEST = (12138, 22911, 14004, 36353, 16734, 45786)
DRAW = "E?OR"


def _keys(moves):
    return {move.placement_key() for move in moves}


def main() -> None:
    lexicon = get_cached_lexicon(default_lexicon_path())
    cases = fixtures(lexicon)
    started = time.perf_counter()
    parity_checks = parity_passes = candidate_evaluations = 0
    results = []
    for index, (shape, rack_text, board) in enumerate(cases):
        rack = _rack(rack_text)
        view = _view(board, rack, lexicon)
        slate = _rank_search_candidates(generate_plays(board, rack, lexicon), view,
                                        candidates=12, candidate_pool="equity_score_union")
        rows = []
        for move in slate:
            leave = _rack("".join(remaining_letters(rack, move.placements)))
            after = _apply(board, move)
            mobility = native_max_play_score(after, leave, lexicon).count
            draw_count = min(7 - len(leave), len(DRAW))
            next_rack = leave + _rack(DRAW[:draw_count])
            next_width = native_max_play_score(after, next_rack, lexicon).count
            rows.append((move, leave, after, next_rack, mobility, next_width))
        candidate_evaluations += len(rows)
        by_score = max(rows, key=lambda row: (row[0].score, tie_key(row[0])))
        by_equity = max(rows, key=lambda row: (equity(board, rack, row[0], lexicon_name=lexicon.name),
                                               row[0].score, tie_key(row[0])))
        by_mobility = max(rows, key=lambda row: (row[4], equity(board, rack, row[0], lexicon_name=lexicon.name),
                                                  row[0].score, tie_key(row[0])))
        for selected in (rows[0], by_score, by_mobility):
            for test_rack in (selected[1], selected[3]):
                parity_checks += 1
                python_moves = generate_plays(selected[2], test_rack, lexicon)
                native_moves = native_list_plays(selected[2], test_rack, lexicon)
                if _keys(python_moves) != _keys(native_moves):
                    raise RuntimeError(f"Python/native move-set parity failure in fixture {index}")
                parity_passes += 1
        results.append({"shape": shape, "rack_type": "blank" if "?" in rack_text else "no_blank",
                        "candidate_evaluations": len(rows),
                        "python_reference_next_slate": FULL_BEST[index],
                        "count_only_mobility_next_slate": by_mobility[5],
                        "all_mobility_choice_matches_reference": by_mobility[5] == FULL_BEST[index],
                        "score_next_slate": by_score[5], "equity_next_slate": by_equity[5]})
    elapsed = time.perf_counter() - started
    match_count = sum(row["all_mobility_choice_matches_reference"] for row in results)
    result = {"experiment_id": "M-444", "status": "COUNT_ONLY_MECHANISM_DIAGNOSTIC_COMPLETE",
              "fixture_count": len(results), "candidate_evaluations": candidate_evaluations,
              "parity_checks": parity_checks, "parity_passes": parity_passes,
              "reference_choice_matches": match_count, "runtime_seconds": round(elapsed, 3),
              "decision": {"exact_sampled_move_set_parity": parity_checks == parity_passes,
                           "all_six_choices_match": match_count == len(results),
                           "runtime_at_most_60s": elapsed <= 60.0,
                           "pass": parity_checks == parity_passes and match_count == len(results) and elapsed <= 60.0},
              "measurements": results,
              "analysis_scope": "M441 synthetic fixtures only; no game seeds or historical traces"}
    output = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-444_count_only_rack_mobility_diagnostic.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "parity_checks": parity_checks,
                      "reference_choice_matches": match_count, "runtime_seconds": result["runtime_seconds"],
                      "pass": result["decision"]["pass"]}, sort_keys=True))


if __name__ == "__main__":
    main()
