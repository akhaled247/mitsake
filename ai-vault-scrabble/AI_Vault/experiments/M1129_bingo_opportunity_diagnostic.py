"""Retrospective M1126 bingo-opportunity accounting; descriptive only."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1129_bingo_opportunity_results.json"


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    report = {"experiment": "M1129", "status": "RETROSPECTIVE_DESCRIPTIVE_ONLY",
              "arms": {}, "limitations": ["archived outcomes are retrospective",
              "legal bingo availability is not a win-probability estimate",
              "only public decision-start states were used"]}
    started = time.perf_counter()
    processed = 0
    for arm in ("M1126_control", "M1126_depth2"):
        grouped = defaultdict(lambda: Counter())
        by_phase = defaultdict(lambda: Counter())
        for cluster in range(1, 41):
            pair = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in pair["games"]:
                spread = float(game["game_summary"]["mitsake_spread"])
                outcome = "win" if spread > 0 else "draw" if spread == 0 else "loss"
                events = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
                pending = None
                for event in events:
                    if event.get("event") == "decision_start":
                        pending = event
                    elif event.get("event") == "decision_complete" and pending:
                        if event.get("engine") != "Mitsake":
                            continue
                        view = parse_view(pending["view"], lex)
                        plays = generate_plays(view.board, view.rack, lex)
                        processed += 1
                        if processed % 100 == 0:
                            print(f"legal move sets={processed} elapsed={time.perf_counter()-started:.1f}s", flush=True)
                        bingos = [move for move in plays if len(move.placements) == 7]
                        selected_bingo = event.get("action", {}).get("kind") == "play" and len(event.get("action", {}).get("placements", [])) == 7
                        counters = (grouped[outcome], by_phase["early" if view.bag_count >= 45 else "middle" if view.bag_count >= 20 else "late"])
                        for counts in counters:
                            counts["decisions"] += 1
                            counts["positions_with_bingo"] += bool(bingos)
                            counts["selected_bingo"] += selected_bingo
                            counts["opportunity_and_selected"] += bool(bingos) and selected_bingo
                            counts["available_bingo_moves"] += len(bingos)
                            counts["bingo_selected_despite_opportunity"] += bool(bingos) and selected_bingo
                            counts["missed_opportunity"] += bool(bingos) and not selected_bingo
                            if bingos:
                                best_bingo = max(move.score for move in bingos)
                                best_score = max((move.score for move in plays), default=0)
                                counts["best_bingo_score_sum"] += best_bingo
                                counts["best_score_sum_when_bingo_available"] += best_score
                                counts["best_score_bingo_top_score"] += best_bingo == best_score
                        pending = None
        def summarize(groups):
            output = {}
            for name, counts in groups.items():
                decisions = counts["decisions"] or 1
                opportunities = counts["positions_with_bingo"]
                output[name] = {**dict(counts),
                    "position_opportunity_rate": opportunities / decisions,
                    "selected_bingo_rate_per_decision": counts["selected_bingo"] / decisions,
                    "conversion_given_opportunity": counts["opportunity_and_selected"] / max(1, opportunities),
                    "missed_opportunity_rate": counts["missed_opportunity"] / max(1, opportunities),
                    "best_bingo_score_mean_when_available": counts["best_bingo_score_sum"] / max(1, opportunities),
                    "best_score_mean_when_bingo_available": counts["best_score_sum_when_bingo_available"] / max(1, opportunities),
                    "best_bingo_ties_or_leads_top_score_rate": counts["best_score_bingo_top_score"] / max(1, opportunities)}
            return output
        report["arms"][arm] = {"by_game_result": summarize(grouped), "by_bag_phase": summarize(by_phase)}
    report["runtime_seconds"] = time.perf_counter() - started
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"runtime_seconds": report["runtime_seconds"], "arms": report["arms"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
