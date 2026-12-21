"""M1175: descriptive first-Mitsake-turn bingoability follow-up."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
PROGRESS = EXP / "M1174_progress.jsonl"
OUT = EXP / "M1175_first_mitsake_rack_bingoability_results.json"


def main() -> int:
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1175 result")
    measures = {row["game_id"]: row for row in (json.loads(line) for line in PROGRESS.read_text(encoding="utf-8").splitlines())}
    records = []
    for arm in ("M1126_control", "M1126_depth2"):
        for cluster in range(1, 41):
            summary = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in summary["games"]:
                raw = measures[game["trace"]]
                if raw["arm"] != arm or raw["cluster"] != cluster or not raw["rows"]:
                    raise RuntimeError("M1174 progress provenance or first turn is missing")
                spread = float(game["game_summary"]["mitsake_spread"])
                outcome = "win" if spread > 0 else "draw" if spread == 0 else "loss"
                first = raw["rows"][0]
                records.append({"arm": arm, "cluster": cluster, "outcome": outcome,
                                "empty_board_bingo": bool(first["rack_intrinsic_bingoable"]),
                                "actual_board_bingo": bool(first["actual_bingo"]),
                                "bag_count": first["bag_count"]})
    if len(records) != 160 or len({(r["arm"], r["cluster"]) for r in records}) != 80:
        raise RuntimeError("expected one first-Mitsake-turn row per game")
    grouped = defaultdict(list)
    for row in records:
        grouped[(row["arm"], row["cluster"], row["outcome"])].append(row)

    rates = {}
    for arm in ("M1126_control", "M1126_depth2"):
        rates[arm] = {}
        for outcome in ("win", "loss"):
            rows = [r for r in records if r["arm"] == arm and r["outcome"] == outcome]
            rates[arm][outcome] = {"games": len(rows),
                                   "empty_board_bingo_games": sum(r["empty_board_bingo"] for r in rows),
                                   "actual_board_bingo_games": sum(r["actual_board_bingo"] for r in rows),
                                   "empty_board_bingo_rate": sum(r["empty_board_bingo"] for r in rows) / len(rows),
                                   "actual_board_bingo_rate": sum(r["actual_board_bingo"] for r in rows) / len(rows)}

    bootstrap = {arm: {"empty_board_bingo_rate": [], "actual_board_bingo_rate": []}
                 for arm in rates}
    rng = np.random.default_rng(1175)
    for _ in range(10000):
        sampled = rng.integers(1, 41, 40)
        for arm in rates:
            outcome_rates = {}
            for outcome in ("win", "loss"):
                rows = [r for cluster in sampled for r in grouped.get((arm, int(cluster), outcome), [])]
                if not rows:
                    outcome_rates[outcome] = (0.0, 0.0)
                else:
                    outcome_rates[outcome] = (sum(r["empty_board_bingo"] for r in rows) / len(rows),
                                              sum(r["actual_board_bingo"] for r in rows) / len(rows))
            for metric_i, metric in enumerate(bootstrap[arm]):
                bootstrap[arm][metric].append(outcome_rates["win"][metric_i] - outcome_rates["loss"][metric_i])

    differences = {}
    for arm in rates:
        differences[arm] = {}
        for metric_i, metric in enumerate(bootstrap[arm]):
            win, loss = rates[arm]["win"], rates[arm]["loss"]
            names = ("empty_board_bingo_rate", "actual_board_bingo_rate")
            differences[arm][metric] = {"win_minus_loss": win[names[metric_i]] - loss[names[metric_i]],
                                        "cluster_bootstrap_95_ci": np.quantile(bootstrap[arm][metric], [.025, .975]).tolist()}
    report = {"experiment": "M1175", "status": "RETROSPECTIVE_DESCRIPTIVE_ONLY",
              "records": len(records), "outcome_rates": rates, "win_loss_differences": differences,
              "bootstrap": {"unit": "M1126 seed cluster", "resamples": 10000, "seed": 1175},
              "raw_first_turn_rows": records,
              "limitations": ["outcome conditioning is retrospective and noncausal",
                              "first-turn rack may be observed after the opponent opening move"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "raw_first_turn_rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
