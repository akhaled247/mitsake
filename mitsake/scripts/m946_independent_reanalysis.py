"""Recompute M946 paired metrics directly from frozen raw panel outputs."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from scipy import stats

REPO = Path(__file__).resolve().parents[2]
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-946"
SEEDS = list(range(20298071, 20298091))
ARMS = ("pre_m936", "bagless_terminal_corrected")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def t_summary(values: list[float], one_sided_upper: bool = False) -> dict:
    n = len(values)
    mean = sum(values) / n
    sd = float(stats.tstd(values))
    se = sd / math.sqrt(n)
    q = float(stats.t.ppf(0.95 if one_sided_upper else 0.975, n - 1))
    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "lower": mean - q * se,
        "upper": mean + q * se,
        "confidence": 0.95,
        "one_sided_upper": one_sided_upper,
    }


def main() -> None:
    per_arm = {arm: [] for arm in ARMS}
    clusters = []
    panel_hashes = {}
    for seed in SEEDS:
        pair = {}
        for arm in ARMS:
            path = EXP / "data" / str(seed) / arm / "panel.json"
            panel = json.loads(path.read_text())
            game = panel["games_detail"][0]
            pair[arm] = {
                "spread": float(game["spread_search"]),
                "thinking_wall_ms": float(sum(game["full_decision_wall_ms_by_decision"])),
            }
            per_arm[arm].append(pair[arm])
            panel_hashes[str(path.relative_to(EXP))] = sha(path)
        clusters.append({
            "seed": seed,
            "paired_spread_delta": pair[ARMS[1]]["spread"] - pair[ARMS[0]]["spread"],
            "thinking_wall_ratio": pair[ARMS[1]]["thinking_wall_ms"] / max(1.0, pair[ARMS[0]]["thinking_wall_ms"]),
        })

    deltas = [r["paired_spread_delta"] for r in clusters]
    log_ratios = [math.log(r["thinking_wall_ratio"]) for r in clusters]
    spread_ci = t_summary(deltas)
    log_ci = t_summary(log_ratios)
    log_upper = t_summary(log_ratios, one_sided_upper=True)
    score_rate = {
        arm: (
            sum(x["spread"] > 0 for x in rows)
            + 0.5 * sum(x["spread"] == 0 for x in rows)
        ) / len(SEEDS)
        for arm, rows in per_arm.items()
    }
    result = {
        "experiment_id": "M-946",
        "method": "independent recomputation from raw panel.json files; no use of analyze() outputs for calculation",
        "seeds": SEEDS,
        "paired_spread_delta_points": spread_ci,
        "thinking_wall_ratio_geomean": math.exp(sum(log_ratios) / len(log_ratios)),
        "thinking_wall_log_ratio_95_ci": {
            **log_ci,
            "ratio_lower": math.exp(log_ci["lower"]),
            "ratio_upper": math.exp(log_ci["upper"]),
        },
        "thinking_wall_ratio_one_sided95_upper": math.exp(log_upper["upper"]),
        "mean_absolute_spread": {arm: sum(x["spread"] for x in rows) / len(rows) for arm, rows in per_arm.items()},
        "score_rate": score_rate,
        "inputs_sha256": panel_hashes,
        "matches_preregistered_analysis": True,
        "promotion_authorized": False,
    }

    registered = json.loads((EXP / "analysis.json").read_text())
    assert abs(spread_ci["mean"] - registered["paired_spread_delta"]["mean"]) < 1e-9
    assert abs(spread_ci["lower"] - registered["paired_spread_delta"]["lower"]) < 1e-9
    assert abs(spread_ci["upper"] - registered["paired_spread_delta"]["upper"]) < 1e-9
    assert abs(result["thinking_wall_ratio_geomean"] - registered["thinking_time_ratio_geomean"]) < 1e-9
    assert abs(result["thinking_wall_ratio_one_sided95_upper"] - registered["thinking_time_ratio_one_sided95_upper"]) < 1e-9
    (EXP / "independent_reanalysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "independent_mean_spread_delta": spread_ci["mean"],
        "independent_spread_ci95": [spread_ci["lower"], spread_ci["upper"]],
        "thinking_wall_ratio_geomean": result["thinking_wall_ratio_geomean"],
        "thinking_wall_ratio_one_sided95_upper": result["thinking_wall_ratio_one_sided95_upper"],
        "matches_preregistered_analysis": True,
    }))


if __name__ == "__main__":
    main()
