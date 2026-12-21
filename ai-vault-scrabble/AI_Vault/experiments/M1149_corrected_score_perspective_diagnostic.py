"""M1149 integrity repair using actor-relative trace score vectors."""
from __future__ import annotations

import hashlib
import json
import random
import time
from collections import defaultdict
from pathlib import Path

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1149_corrected_score_perspective_results.json"


def cluster_ci(rows, reps=10000):
    by = defaultdict(list)
    for row in rows:
        by[row["cluster"]].append(row)
    clusters = sorted(by)
    rng = random.Random(1149)
    values = []
    for _ in range(reps):
        sample = [r for cluster in (rng.choice(clusters) for _ in clusters) for r in by[cluster]]
        losses = [r for r in sample if r["outcome"] == "loss"]
        if losses:
            values.append(sum(r["entry_lead_bag_le_7"] is not None and r["entry_lead_bag_le_7"] > 0
                              for r in losses) / len(losses))
    values.sort()
    return [values[int(.025 * len(values))], values[int(.975 * len(values)) - 1]]


def main():
    if OUT.exists():
        raise RuntimeError("corrected M1149 output exists; refusing overwrite")
    started = time.perf_counter()
    rows = []
    for cluster in range(1, 41):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in summary["games"]:
            events = [json.loads(s) for s in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
            starts = []
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                elif event.get("event") == "decision_complete" and pending is not None:
                    if event.get("engine") != pending.get("engine"):
                        raise RuntimeError(f"actor pair mismatch: {game['trace']}")
                    if pending.get("engine") == "Mitsake":
                        score = pending["view"]["scores"]
                        starts.append({"bag": int(pending["view"]["bag_count"]),
                                       "lead": int(score[0]) - int(score[1])})
                    pending = None
            spread = int(game["game_summary"]["mitsake_spread"])
            outcome = "win" if spread > 0 else "loss" if spread < 0 else "draw"
            rows.append({"cluster": cluster, "trace": game["trace"], "spread": spread,
                         "outcome": outcome,
                         "entry_lead_bag_le_14": next((x["lead"] for x in starts if x["bag"] <= 14), None),
                         "entry_lead_bag_le_7": next((x["lead"] for x in starts if x["bag"] <= 7), None),
                         "entry_bag_le_14": next((x["bag"] for x in starts if x["bag"] <= 14), None),
                         "entry_bag_le_7": next((x["bag"] for x in starts if x["bag"] <= 7), None),
                         "mitsake_decisions": len(starts)})
    groups = {}
    for label in ("all", "win", "loss", "draw"):
        subset = rows if label == "all" else [r for r in rows if r["outcome"] == label]
        groups[label] = {"n": len(subset),
                         "reached_bag_le_14": sum(r["entry_lead_bag_le_14"] is not None for r in subset),
                         "reached_bag_le_7": sum(r["entry_lead_bag_le_7"] is not None for r in subset),
                         "ahead_at_bag_le_14": sum(r["entry_lead_bag_le_14"] is not None and r["entry_lead_bag_le_14"] > 0 for r in subset),
                         "ahead_at_bag_le_7": sum(r["entry_lead_bag_le_7"] is not None and r["entry_lead_bag_le_7"] > 0 for r in subset),
                         "mean_lead_at_bag_le_14": sum(r["entry_lead_bag_le_14"] for r in subset if r["entry_lead_bag_le_14"] is not None) /
                                                   max(1, sum(r["entry_lead_bag_le_14"] is not None for r in subset)),
                         "mean_lead_at_bag_le_7": sum(r["entry_lead_bag_le_7"] for r in subset if r["entry_lead_bag_le_7"] is not None) /
                                                 max(1, sum(r["entry_lead_bag_le_7"] is not None for r in subset))}
    losses = [r for r in rows if r["outcome"] == "loss"]
    fraction = sum(r["entry_lead_bag_le_7"] is not None and r["entry_lead_bag_le_7"] > 0 for r in losses) / max(1, len(losses))
    result = {"experiment": "M1149", "status": "CORRECTED_AFTER_INTEGRITY_STOP",
              "score_convention": "actor-relative scores[0]=current actor, scores[1]=opponent; at Mitsake decisions lead=scores[0]-scores[1]",
              "groups": groups, "loss_positive_lead_at_bag_le_7_fraction": fraction,
              "loss_positive_lead_cluster_bootstrap_95_ci": cluster_ci(rows),
              "runtime_seconds": time.perf_counter() - started, "rows": rows,
              "limitations": ["retrospective outcome strata", "entry lead alone is not causal attribution"]}
    result["sha256"] = {str(Path(__file__)): hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
