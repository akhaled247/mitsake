"""M1159: retrospective audit of Mitsake's legal bingo availability and choices."""
from __future__ import annotations

import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key


def cluster_bootstrap(rows: list[dict], metric: str, seed: int) -> list[float]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(row)
    ids = sorted(grouped)
    rng = random.Random(seed)
    estimates = []
    for _ in range(10_000):
        sample = [row for _ in ids for row in grouped[rng.choice(ids)]]
        turns = sum(int(row["turns"]) for row in sample)
        available = sum(int(row["available_count"]) for row in sample)
        selected = sum(int(row["selected_count"]) for row in sample)
        score_gap = sum(float(row["score_gap_sum"]) for row in sample)
        denominator = {"availability_rate": turns,
                       "selection_given_available": available,
                       "mean_best_bingo_minus_chosen_score": available}[metric]
        numerator = {"availability_rate": available,
                     "selection_given_available": selected,
                     "mean_best_bingo_minus_chosen_score": score_gap}[metric]
        estimates.append(numerator / max(1, denominator))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def summarize(rows: list[dict], label: str) -> dict:
    by_cluster: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        by_cluster[int(row["cluster"])].append(row)
    cluster_rows = []
    for cluster, group in by_cluster.items():
        n = len(group)
        available = sum(row["bingo_available"] for row in group)
        selected = sum(row["bingo_selected"] for row in group)
        eligible = [row for row in group if row["bingo_available"]]
        cluster_rows.append({
            "cluster": cluster,
            "turns": n,
            "available_count": available,
            "selected_count": selected,
            "available_nonselected": available - selected,
            "score_gap_sum": sum(row["best_bingo_minus_chosen_score"] for row in eligible),
        })
    result = {"stratum": label, "turns": len(rows), "clusters": len(by_cluster)}
    for metric in ("availability_rate", "selection_given_available", "mean_best_bingo_minus_chosen_score"):
        turns = sum(row["turns"] for row in cluster_rows)
        available = sum(row["available_count"] for row in cluster_rows)
        selected = sum(row["selected_count"] for row in cluster_rows)
        score_gap = sum(row["score_gap_sum"] for row in cluster_rows)
        result[metric] = {
            "availability_rate": available / max(1, turns),
            "selection_given_available": selected / max(1, available),
            "mean_best_bingo_minus_chosen_score": score_gap / max(1, available),
        }[metric]
        result[metric + "_cluster_bootstrap_95_ci"] = cluster_bootstrap(
            cluster_rows, metric, 1159 + sum(map(ord, label + metric))
        )
    result["available_turns"] = sum(row["available_count"] for row in cluster_rows)
    result["selected_bingo_turns"] = sum(row["selected_count"] for row in cluster_rows)
    result["available_bingo_not_selected_turns"] = sum(row["available_nonselected"] for row in cluster_rows)
    return result


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows: list[dict] = []
    actual_bingo_count = 0
    for cluster in range(1, 41):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            spread = float(game["game_summary"]["mitsake_spread"])
            outcome = "win" if spread > 0 else "loss" if spread < 0 else "draw"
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
                view = parse_view(pending["view"], lexicon)
                plays = generate_plays(view.board, view.rack, lexicon)
                bingoes = [move for move in plays if len(move.placements) == 7]
                action = event.get("action", {})
                chosen_key = action_key(action) if action.get("kind") == "play" else None
                chosen = next((move for move in plays if move.placement_key() == chosen_key), None)
                if chosen_key is not None and chosen is None:
                    raise RuntimeError(f"chosen move not legal in replay cluster={cluster} game={game_index}")
                selected = bool(chosen and len(chosen.placements) == 7)
                actual_bingo_count += int(selected)
                bag = int(pending["view"]["bag_count"])
                rows.append({
                    "cluster": cluster,
                    "game": game_index,
                    "outcome": outcome,
                    "phase": "early" if bag >= 45 else "middle" if bag >= 20 else "late",
                    "bag_count": bag,
                    "rack": pending["view"]["rack"],
                    "action": event.get("notation"),
                    "chosen_score": float(event.get("score", 0)),
                    "bingo_available": bool(bingoes),
                    "bingo_selected": selected,
                    "bingo_count": len(bingoes),
                    "best_bingo_score": max((move.score for move in bingoes), default=None),
                    "best_bingo_minus_chosen_score": (
                        max(move.score for move in bingoes) - chosen.score
                        if bingoes and chosen is not None else 0.0
                    ),
                })
                pending = None

    strata = {}
    for outcome in ("all", "win", "loss"):
        for phase in ("all", "early", "middle", "late"):
            selected_rows = [row for row in rows
                             if (outcome == "all" or row["outcome"] == outcome)
                             and (phase == "all" or row["phase"] == phase)]
            if selected_rows:
                strata[f"{outcome}_{phase}"] = summarize(selected_rows, f"{outcome}_{phase}")

    report = {
        "experiment": "M1159",
        "status": "RETROSPECTIVE_EXACT_RACK_BINGO_AVAILABILITY_DIAGNOSTIC",
        "source": "M1126 depth-2 panel, 80 games / 40 independent seed clusters",
        "mitsake_turns": len(rows),
        "actual_bingoes_reconstructed": actual_bingo_count,
        "strata": strata,
        "records": rows,
        "limitations": [
            "retrospective outcome stratification is confounded",
            "legal bingo availability does not show that choosing it improves game outcome",
            "best bingo score minus chosen score is a point contrast, not equity or win probability",
            "bootstrap resamples independent seed clusters, not individual turns",
        ],
    }
    target = EXP / "M1159_mitsake_available_bingo_results.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"turns": len(rows), "actual_bingoes": actual_bingo_count, "strata": strata}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
