"""M1148 retrospective KLV root-admission opportunity audit."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1148_klv_root_admission_results.json"
PROGRESS = EXP / "M1148_klv_root_admission_progress.jsonl"
FIX = EXP / "M1148_frozen_cohort.json"


def move_id(move):
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]


def bootstrap_diff(rows, reps=10000):
    by_cluster = defaultdict(list)
    for row in rows:
        by_cluster[row["cluster"]].append(row)
    clusters = sorted(by_cluster)
    rng = random.Random(1148)
    vals = []
    for _ in range(reps):
        selected = [rng.choice(clusters) for _ in clusters]
        sample = [row for cluster in selected for row in by_cluster[cluster]]
        loss = [r for r in sample if r["outcome"] == "loss"]
        win = [r for r in sample if r["outcome"] == "win"]
        if loss and win:
            vals.append(sum(r["near_score_leave_outsider"] for r in loss) / len(loss) -
                        sum(r["near_score_leave_outsider"] for r in win) / len(win))
    vals.sort()
    return [vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1]] if vals else None


def summarize(rows):
    out = {}
    for label in ("all", "win", "loss"):
        subset = rows if label == "all" else [r for r in rows if r["outcome"] == label]
        n = len(subset)
        out[label] = {"n": n,
                      "near_score_leave_outsider": sum(r["near_score_leave_outsider"] for r in subset),
                      "rate": sum(r["near_score_leave_outsider"] for r in subset) / n if n else None,
                      "recorded_action_in_top6": sum(r["recorded_action_in_top6"] for r in subset),
                      "mean_leave_gain": sum(r["leave_gain"] for r in subset if r["leave_gain"] is not None) /
                                         max(1, sum(r["leave_gain"] is not None for r in subset)),
                      "mean_score_gap_to_sixth": sum(r["score_gap_to_sixth"] for r in subset if r["score_gap_to_sixth"] is not None) /
                                                 max(1, sum(r["score_gap_to_sixth"] is not None for r in subset))}
    return out


def main():
    started = time.perf_counter()
    if any(path.exists() for path in (OUT, FIX)):
        raise RuntimeError("M1148 artifacts already exist; refusing overwrite")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lex.name):
        raise RuntimeError("local NWL23 KLV2 unavailable")
    rows = []
    PROGRESS.write_text("", encoding="utf-8")
    processed = 0
    for cluster in range(1, 41):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in summary["games"]:
            pending = None
            for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines():
                event = json.loads(line)
                if event.get("event") == "decision_start":
                    pending = event
                    continue
                if event.get("event") != "decision_complete" or pending is None:
                    continue
                if event.get("engine") != "Mitsake":
                    pending = None
                    continue
                action = event.get("action", {})
                raw = pending["view"]
                pending = None
                if action.get("kind") != "play" or len(raw["rack"]) != 7 or int(raw["bag_count"]) < 7:
                    continue
                view = parse_view(raw, lex)
                if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or \
                        view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100:
                    raise RuntimeError(f"public inventory mismatch cluster {cluster}")
                plays = generate_plays(view.board, view.rack, lex)
                chosen = next((m for m in plays if m.placement_key() == action_key(action)), None)
                if chosen is None:
                    raise RuntimeError(f"recorded action illegal at cluster {cluster}")
                if len(plays) < 6:
                    continue
                top6 = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                top_ids = {move_id(m) for m in top6}
                top_leave = max(leave_value(remaining_letters(list(view.rack), m.placements), lexicon_name=lex.name)
                                for m in top6)
                sixth_score = top6[-1].score
                outsider_rows = []
                for move in plays:
                    if move_id(move) in top_ids or move.score < sixth_score - 10:
                        continue
                    lv = leave_value(remaining_letters(list(view.rack), move.placements), lexicon_name=lex.name)
                    gain = lv - top_leave
                    if gain >= 1.0:
                        outsider_rows.append((gain, move.score, move_id(move), move))
                outsider = max(outsider_rows, key=lambda x: (x[0], x[1], x[2])) if outsider_rows else None
                payload = json.dumps({"view": raw, "action": action}, sort_keys=True, separators=(",", ":"))
                rows.append({"cluster": cluster, "trace": game["trace"],
                             "view_action_sha256": hashlib.sha256(payload.encode()).hexdigest(),
                             "phase": "early" if view.bag_count >= 45 else
                             "middle" if view.bag_count >= 20 else "late", "bag_count": view.bag_count,
                             "recorded_action_in_top6": move_id(chosen) in top_ids,
                             "near_score_leave_outsider": outsider is not None,
                             "leave_gain": outsider[0] if outsider else None,
                             "outsider_score": outsider[1] if outsider else None,
                             "score_gap_to_sixth": outsider[1] - sixth_score if outsider else None,
                             "outsider_id": outsider[2] if outsider else None,
                             "legal_moves": len(plays), "sixth_score": sixth_score,
                             "top6_max_leave": top_leave})
                processed += 1
                if processed % 100 == 0:
                    with PROGRESS.open("a", encoding="utf-8") as f:
                        f.write(json.dumps({"decisions": processed, "elapsed_seconds": time.perf_counter() - started}) + "\n")
    FIX.write_text(json.dumps({"experiment": "M1148", "status": "OUTCOME_BLIND_COHORT_FROZEN",
                               "eligible_decisions": len(rows),
                               "fixtures": [{k: r[k] for k in ("cluster", "trace", "view_action_sha256", "phase", "bag_count")}
                                            for r in rows]}, indent=2) + "\n", encoding="utf-8")
    outcomes = {}
    for cluster in range(1, 41):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in summary["games"]:
            spread = int(game["game_summary"]["mitsake_spread"])
            outcomes[game["trace"]] = (spread, "win" if spread > 0 else "loss" if spread < 0 else "draw")
    for row in rows:
        row["spread"], row["outcome"] = outcomes[row["trace"]]
    grouped = summarize(rows)
    result = {"experiment": "M1148", "status": "COMPLETE_RETROSPECTIVE_DIAGNOSTIC",
              "eligible_decisions": len(rows), "summary": summarize(rows),
              "loss_minus_win_rate": grouped["loss"]["rate"] - grouped["win"]["rate"],
              "loss_minus_win_cluster_bootstrap_95_ci": bootstrap_diff(rows),
              "runtime_seconds": time.perf_counter() - started,
              "lexicon_path": str(default_lexicon_path()), "klv2_path": str(configured_klv2_path()),
              "rows": rows,
              "limitations": ["outcome strata are retrospective and confounded", "higher leave is not utility or win probability", "six roots use current static-equity ranking"]}
    repo = Path(__file__).resolve().parents[3]
    paths = [Path(__file__), Path(default_lexicon_path()), Path(configured_klv2_path()),
             repo / "mitsake/scrabble_engine/agents.py", repo / "mitsake/scrabble_engine/evaluate.py"]
    result["sha256"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
