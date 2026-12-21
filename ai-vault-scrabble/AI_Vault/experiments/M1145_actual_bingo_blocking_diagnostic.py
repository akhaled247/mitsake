"""M1145 retrospective actual-rack bingo blocking diagnostic."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.agents import _board_after
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.rules import IllegalMove, Placement, score_placements
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1145_actual_bingo_blocking_results.json"
FIX = EXP / "M1145_actual_bingo_blocking_fixtures.json"
PROGRESS = EXP / "M1145_actual_bingo_blocking_progress.jsonl"


def action_key(action):
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                        for p in action.get("placements", [])))


def rack_from_view(view):
    return tuple(Tile("?", True) if c == "?" else Tile(c.upper(), c.islower()) for c in view["rack"])


def main():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter()
    contexts = []
    for cluster in range(1, 41):
        pair = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in pair["games"]:
            spread = int(game["game_summary"]["mitsake_spread"])
            result = "win" if spread > 0 else "loss" if spread < 0 else "draw"
            events = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
            pairs = []
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                elif event.get("event") == "decision_complete" and pending is not None:
                    pairs.append((pending, event))
                    pending = None
            for i in range(len(pairs) - 1):
                mstart, mend = pairs[i]
                qstart, qend = pairs[i + 1]
                if (mend.get("engine") != "Mitsake" or qstart.get("engine") != "Quackle Toronto"
                        or qend.get("engine") != "Quackle Toronto"):
                    continue
                qa = qend.get("action", {})
                if qa.get("kind") != "play" or len(qa.get("placements", [])) != 7:
                    continue
                ma = mend.get("action", {})
                if ma.get("kind") != "play":
                    continue
                mv = mstart["view"]
                qv = qstart["view"]
                contexts.append({"cluster": cluster, "game": game["trace"], "result": result,
                                 "spread": spread, "m_view": mv, "m_action": ma,
                                 "q_view": qv, "q_action": qa})
    fixture_rows = []
    for c in contexts:
        canonical = json.dumps({"m_view": c["m_view"], "m_action": c["m_action"],
                                "q_view": c["q_view"], "q_action": c["q_action"]},
                               sort_keys=True, separators=(",", ":"))
        fixture_rows.append({"cluster": c["cluster"], "trace": c["game"], "result": c["result"],
                             "context_sha256": hashlib.sha256(canonical.encode()).hexdigest()})
    FIX.write_text(json.dumps({"experiment": "M1145", "contexts": fixture_rows}, indent=2) + "\n", encoding="utf-8")
    PROGRESS.write_text("", encoding="utf-8")

    results = []
    failures = Counter()
    for i, c in enumerate(contexts, 1):
        mv = parse_view(c["m_view"], lex)
        legal = generate_plays(mv.board, mv.rack, lex)
        recorded = next((m for m in legal if m.placement_key() == action_key(c["m_action"])), None)
        if recorded is None:
            failures["mitsake_recorded_action_not_generated"] += 1
            continue
        qv = parse_view(c["q_view"], lex)
        q_placements = tuple(Placement(int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                             for p in c["q_action"]["placements"])
        try:
            score_placements(qv.board, q_placements, lex, direction=c["q_action"].get("direction"))
        except IllegalMove:
            failures["quackle_recorded_bingo_not_generated"] += 1
            continue
        try:
            score_placements(_board_after(mv.board, recorded), q_placements, lex, direction=c["q_action"].get("direction"))
        except IllegalMove:
            failures["observed_bingo_not_legal_after_recorded_move"] += 1
            continue
        alternatives = [m for m in legal if m.score >= recorded.score - 5 and m.placement_key() != recorded.placement_key()]
        alternatives.sort(key=lambda m: (-m.score, tie_key(m)))
        blockers = []
        for alt in alternatives:
            after = _board_after(mv.board, alt)
            try:
                score_placements(after, q_placements, lex, direction=c["q_action"].get("direction"))
                observed_still_legal = True
            except IllegalMove:
                observed_still_legal = False
            if not observed_still_legal:
                blockers.append({"score": alt.score, "score_cost": recorded.score - alt.score,
                                 "move": alt.main_word, "row": alt.row, "col": alt.col,
                                 "direction": alt.direction})
        results.append({"cluster": c["cluster"], "trace": c["game"], "result": c["result"],
                        "spread": c["spread"], "bag_count": int(mv.bag_count),
                        "recorded_score": recorded.score, "quackle_bingo": c["q_action"].get("notation"),
                        "opponent_rack": c["q_view"]["rack"],
                        "legal_root_plays": len(legal), "near_score_alternatives": len(alternatives),
                        "observed_bingo_legal": True, "blockers": blockers,
                        "min_blocker_cost": min((b["score_cost"] for b in blockers), default=None)})
        if i % 10 == 0:
            with PROGRESS.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"contexts": i, "valid": len(results), "failures": dict(failures),
                                    "elapsed_seconds": time.perf_counter() - started}) + "\n")
    grouped = defaultdict(list)
    by_cluster = defaultdict(lambda: defaultdict(list))
    for row in results:
        grouped[row["result"]].append(row)
        by_cluster[row["result"]][row["cluster"]].append(row)
    summary = {}
    for key in ("all", "win", "loss", "draw"):
        rows = results if key == "all" else grouped[key]
        summary[key] = {"n": len(rows), "with_affordable_blocker": sum(bool(r["blockers"]) for r in rows),
                        "rate": sum(bool(r["blockers"]) for r in rows) / len(rows) if rows else None,
                        "median_min_blocker_cost": sorted(r["min_blocker_cost"] for r in rows if r["min_blocker_cost"] is not None)[len([r for r in rows if r["min_blocker_cost"] is not None]) // 2] if any(r["min_blocker_cost"] is not None for r in rows) else None}
    report = {"experiment": "M1145", "status": "RETROSPECTIVE_DIAGNOSTIC", "contexts_found": len(contexts),
              "contexts_valid": len(results), "integrity_failures": dict(failures), "summary": summary,
              "runtime_seconds": time.perf_counter() - started,
              "lexicon_path": str(default_lexicon_path()), "results": results,
              "limitations": ["uses Quackle's subsequently revealed rack retrospectively", "does not recompute changed draws or later decisions", "blocking a bingo is not equivalent to improving win probability", "outcome strata are retrospective and confounded"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))


if __name__ == "__main__":
    main()
