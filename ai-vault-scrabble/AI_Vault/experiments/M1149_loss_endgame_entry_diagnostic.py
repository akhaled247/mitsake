"""M1149 public score/bag trajectory audit of M1126 depth-2 outcomes."""
from __future__ import annotations

import hashlib
import json
import random
import time
from collections import defaultdict
from pathlib import Path

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1149_loss_endgame_entry_results.json"
FIX = EXP / "M1149_loss_endgame_entry_fixtures.json"


def cluster_ci(rows, reps=10000):
    by = defaultdict(list)
    for row in rows:
        by[row["cluster"]].append(row)
    clusters = sorted(by)
    rng = random.Random(1149)
    values = []
    for _ in range(reps):
        sample = [row for cluster in (rng.choice(clusters) for _ in clusters) for row in by[cluster]]
        losses = [r for r in sample if r["outcome"] == "loss"]
        if losses:
            values.append(sum(r["entry_lead_bag_le_7"] is not None and r["entry_lead_bag_le_7"] > 0
                              for r in losses) / len(losses))
    values.sort()
    return [values[int(.025 * len(values))], values[int(.975 * len(values)) - 1]]


def main():
    started = time.perf_counter()
    rows = []
    for cluster in range(1, 41):
        pair = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in pair["games"]:
            trace_path = EXP / game["trace"]
            events = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
            starts = []
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                elif event.get("event") == "decision_complete" and pending is not None:
                    if event.get("engine") != pending.get("engine"):
                        raise RuntimeError(f"actor pairing mismatch in {game['trace']}")
                    if pending.get("engine") == "Mitsake":
                        view = pending["view"]
                        seat = int(pending["actor_seat"])
                        scores = view["scores"]
                        bag = int(view["bag_count"])
                        lead = int(scores[seat]) - int(scores[1 - seat])
                        starts.append({"bag": bag, "lead": lead, "action": event.get("notation"),
                                       "action_kind": event.get("action", {}).get("kind")})
                    pending = None
            if not events or events[-1].get("event") != "game_complete":
                # Historical traces carry terminal summaries outside JSONL; completion is proved by the audited pair record.
                if not game.get("terminal") or game.get("audit_status") != "PASS":
                    raise RuntimeError(f"trace lacks audited terminal status: {game['trace']}")
            spread = int(game["game_summary"]["mitsake_spread"])
            row = {"cluster": cluster, "trace": game["trace"], "spread": spread,
                   "outcome": "win" if spread > 0 else "loss" if spread < 0 else "draw",
                   "entry_lead_bag_le_14": next((x["lead"] for x in starts if x["bag"] <= 14), None),
                   "entry_lead_bag_le_7": next((x["lead"] for x in starts if x["bag"] <= 7), None),
                   "entry_bag_le_14": next((x["bag"] for x in starts if x["bag"] <= 14), None),
                   "entry_bag_le_7": next((x["bag"] for x in starts if x["bag"] <= 7), None),
                   "mitsake_decisions": len(starts)}
            rows.append(row)
    FIX.write_text(json.dumps({"experiment": "M1149", "cohort_frozen": True,
                               "games": [{k: r[k] for k in ("cluster", "trace", "mitsake_decisions")}
                                         for r in rows]}, indent=2) + "\n", encoding="utf-8")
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
    paths = [Path(__file__), EXP / "M1126_depth2_panel_summary.json"]
    result = {"experiment": "M1149", "status": "COMPLETE_RETROSPECTIVE_TRAJECTORY_DIAGNOSTIC",
              "groups": groups, "loss_positive_lead_at_bag_le_7_fraction": fraction,
              "loss_positive_lead_cluster_bootstrap_95_ci": cluster_ci(rows),
              "routing_rule": ">=25% positive late-entry lead prioritizes late conversion; otherwise earlier-phase causes",
              "runtime_seconds": time.perf_counter() - started, "rows": rows,
              "limitations": ["retrospective outcomes", "entry lead alone is not causal attribution", "late exact policy may differ by build"]}
    result["sha256"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
