"""M1151 actor-relative score deficit onset by game phase."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1151_deficit_onset_results.json"
FIX = EXP / "M1151_frozen_trajectories.json"


def phase(bag):
    if bag >= 45: return "early"
    if bag >= 20: return "middle"
    if bag >= 8: return "late"
    return "endgame"


def bootstrap_mean(rows, key, reps=10000):
    by = defaultdict(list)
    for r in rows: by[r["cluster"]].append(r)
    clusters = sorted(by)
    rng = random.Random(1151 + sum(map(ord, key)))
    means = []
    for _ in range(reps):
        sample = [r for c in (rng.choice(clusters) for _ in clusters) for r in by[c]]
        values = [r[key] for r in sample if r.get(key) is not None]
        if values: means.append(sum(values) / len(values))
    means.sort()
    return [means[int(.025 * len(means))], means[int(.975 * len(means)) - 1]] if means else None


def main():
    if any(p.exists() for p in (OUT, FIX)):
        raise RuntimeError("M1151 artifacts exist; refusing overwrite")
    started = time.perf_counter()
    raw_rows = []
    for cluster in range(1, 41):
        pair = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in pair["games"]:
            events = [json.loads(s) for s in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
            trajectory = []
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                elif event.get("event") == "decision_complete" and pending is not None:
                    if event.get("engine") != pending.get("engine"):
                        raise RuntimeError(f"actor pairing mismatch {game['trace']}")
                    if pending.get("engine") == "Mitsake":
                        view = pending["view"]
                        score = view["scores"]
                        bag = int(view["bag_count"])
                        trajectory.append({"bag": bag, "phase": phase(bag),
                                           "lead": int(score[0]) - int(score[1])})
                    pending = None
            if game.get("audit_status") != "PASS" or not game.get("terminal"):
                raise RuntimeError(f"M1126 game not independently audited: {game['trace']}")
            phase_leads = {}
            for name in ("early", "middle", "late", "endgame"):
                first = next((x for x in trajectory if x["phase"] == name), None)
                phase_leads[name] = first["lead"] if first else None
            ever_ahead = False
            crossing = None
            for x in trajectory:
                if x["lead"] > 0:
                    ever_ahead = True
                elif ever_ahead and x["lead"] <= 0 and crossing is None:
                    crossing = {"bag": x["bag"], "phase": x["phase"], "lead": x["lead"]}
            spread = int(game["game_summary"]["mitsake_spread"])
            raw_rows.append({"cluster": cluster, "trace": game["trace"], "spread": spread,
                             "trajectory": trajectory, "phase_leads": phase_leads,
                             "ever_ahead": ever_ahead, "first_nonpositive_after_ahead": crossing})
    FIX.write_text(json.dumps({"experiment": "M1151", "status": "TRAJECTORIES_FROZEN_BEFORE_OUTCOME_JOIN",
                               "games": [{"cluster": r["cluster"], "trace": r["trace"],
                                          "phase_leads": r["phase_leads"], "trajectory": r["trajectory"]}
                                         for r in raw_rows]}, indent=2) + "\n", encoding="utf-8")
    for row in raw_rows:
        row["outcome"] = "win" if row["spread"] > 0 else "loss" if row["spread"] < 0 else "draw"
    losses = [r for r in raw_rows if r["outcome"] == "loss"]
    phase_summary = {}
    for name in ("early", "middle", "late", "endgame"):
        values = [r["phase_leads"][name] for r in losses if r["phase_leads"][name] is not None]
        key = f"loss_{name}_lead"
        wrapped = [{**r, key: r["phase_leads"][name]} for r in losses]
        phase_summary[name] = {"n": len(values), "mean": statistics.mean(values) if values else None,
                               "median": statistics.median(values) if values else None,
                               "cluster_bootstrap_95_ci_mean": bootstrap_mean(wrapped, key)}
    crossing_counts = {name: sum(r["first_nonpositive_after_ahead"] is not None and
                                 r["first_nonpositive_after_ahead"]["phase"] == name for r in losses)
                       for name in ("early", "middle", "late", "endgame")}
    never_ahead = sum(not r["ever_ahead"] for r in losses)
    first_middle_nonpositive = sum(r["phase_leads"]["middle"] is not None and r["phase_leads"]["middle"] <= 0
                                   for r in losses)
    result = {"experiment": "M1151", "status": "COMPLETE_RETROSPECTIVE_DEFICIT_DIAGNOSTIC",
              "loss_count": len(losses), "loss_phase_leads": phase_summary,
              "loss_first_crossing_by_phase": crossing_counts, "losses_never_ahead": never_ahead,
              "losses_nonpositive_at_first_middle_view": first_middle_nonpositive,
              "early_or_mid_or_never_ahead_fraction": (first_middle_nonpositive + never_ahead) / max(1, len(losses)),
              "rows": raw_rows, "runtime_seconds": time.perf_counter() - started,
              "limitations": ["retrospective game outcomes", "score deficit timing is not causal move attribution"]}
    result["sha256"] = {str(Path(__file__)): hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                         str(FIX): hashlib.sha256(FIX.read_bytes()).hexdigest()}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
