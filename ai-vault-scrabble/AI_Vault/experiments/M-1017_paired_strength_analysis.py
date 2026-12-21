#!/usr/bin/env python3
"""One-shot M-1017 paired cluster analysis (control vs treatment vs Macondo)."""

from __future__ import annotations

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, stdev
from typing import Any

try:
    import scipy.stats as st
except ImportError:
    st = None  # type: ignore[assignment]

SCRIPT_PATH = Path(__file__).resolve()
EXP_DIR = SCRIPT_PATH.parent
REPO_ROOT = SCRIPT_PATH.parents[3]
SEED_REGISTRY = REPO_ROOT / "docs" / "plan" / "benchmark-seeds.md"
BASE_SEED = 20301435
CLUSTER_COUNT = 40
SPREAD_GATE_MEAN = 8.0


def _t_crit(df: int, alpha: float = 0.025) -> float:
    if st is None:
        raise SystemExit("scipy required for Student-t CIs")
    return float(st.t.ppf(1.0 - alpha, df=df))


def _cluster_seed(game_index: int) -> int:
    return BASE_SEED + game_index // 2


def _wall_total(row: dict[str, Any]) -> float:
    if row.get("full_decision_wall_ms_total") is not None:
        return float(row["full_decision_wall_ms_total"])
    parts = row.get("full_decision_wall_ms_by_decision") or []
    if not parts:
        raise ValueError("missing full_decision wall")
    return float(sum(float(x) for x in parts))


def _cpu_total(row: dict[str, Any]) -> float | None:
    if row.get("full_decision_process_cpu_ms_total") is not None:
        return float(row["full_decision_process_cpu_ms_total"])
    parts = row.get("full_decision_process_cpu_ms_by_decision")
    if not parts:
        return None
    return float(sum(float(x) for x in parts))


def _load_arm(path: Path, label: str) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    games = payload.get("games_detail") or []
    if len(games) != 80:
        raise SystemExit(f"{label}: expected 80 games, got {len(games)}")
    for index, row in enumerate(games):
        if int(row.get("seed", -1)) != _cluster_seed(index):
            raise SystemExit(f"{label}: seed mismatch at index {index}")
        _wall_total(row)
    return payload


def _cluster_stats(arm_games: list[dict[str, Any]]) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    for k in range(CLUSTER_COUNT):
        g0, g1 = arm_games[2 * k], arm_games[2 * k + 1]
        spread_mean = 0.5 * (float(g0["spread_search"]) + float(g1["spread_search"]))
        wall_mean = 0.5 * (_wall_total(g0) + _wall_total(g1))
        cpu0, cpu1 = _cpu_total(g0), _cpu_total(g1)
        cpu_mean = None
        if cpu0 is not None and cpu1 is not None:
            cpu_mean = 0.5 * (cpu0 + cpu1)
        clusters.append(
            {
                "seed": BASE_SEED + k,
                "spread_mean": spread_mean,
                "wall_mean_ms": wall_mean,
                "cpu_mean_ms": cpu_mean,
            }
        )
    return clusters


def _mean_ci(values: list[float]) -> dict[str, float]:
    n = len(values)
    m = mean(values)
    if n < 2:
        return {"mean": m, "ci_lower": m, "ci_upper": m, "n": n}
    se = stdev(values) / math.sqrt(n)
    tc = _t_crit(n - 1)
    return {"mean": m, "ci_lower": m - tc * se, "ci_upper": m + tc * se, "n": n, "se": se}


def _wdl(games: list[dict[str, Any]]) -> dict[str, int]:
    w = d = l = 0
    for row in games:
        s = int(row["spread_search"])
        if s > 0:
            w += 1
        elif s == 0:
            d += 1
        else:
            l += 1
    return {"wins": w, "draws": d, "losses": l}


def _cap_hits_total(games: list[dict[str, Any]]) -> int:
    return int(sum(int(row.get("depth2_cap_hits") or 0) for row in games))


def _mark_consumed() -> None:
    text = SEED_REGISTRY.read_text(encoding="utf-8")
    old = f"| {BASE_SEED} | {CLUSTER_COUNT} | {BASE_SEED + CLUSTER_COUNT - 1} | INVOKED_RETIRED |"
    new = f"| {BASE_SEED} | {CLUSTER_COUNT} | {BASE_SEED + CLUSTER_COUNT - 1} | CONSUMED |"
    if old in text:
        SEED_REGISTRY.write_text(text.replace(old, new, 1), encoding="utf-8")


def analyze(control_path: Path, treatment_path: Path) -> dict[str, Any]:
    control = _load_arm(control_path, "control")
    treatment = _load_arm(treatment_path, "treatment")
    c_games = control["games_detail"]
    t_games = treatment["games_detail"]
    c_clusters = _cluster_stats(c_games)
    t_clusters = _cluster_stats(t_games)
    deltas = [t["spread_mean"] - c["spread_mean"] for c, t in zip(c_clusters, t_clusters)]
    delta_ci = _mean_ci(deltas)
    treatment_abs = _mean_ci([c["spread_mean"] for c in t_clusters])
    control_abs = _mean_ci([c["spread_mean"] for c in c_clusters])
    primary_pass = delta_ci["mean"] >= SPREAD_GATE_MEAN and delta_ci["ci_lower"] > 0.0
    secondary_abs_pass = treatment_abs["ci_lower"] > 0.0

    c_wall_clusters = [c["wall_mean_ms"] for c in c_clusters]
    t_wall_clusters = [t["wall_mean_ms"] for t in t_clusters]
    wall_delta = [t - c for c, t in zip(c_wall_clusters, t_wall_clusters)]
    wall_delta_ci = _mean_ci(wall_delta)
    wall_control_ci = _mean_ci(c_wall_clusters)
    wall_treatment_ci = _mean_ci(t_wall_clusters)

    cpu_pairs = [
        (c["cpu_mean_ms"], t["cpu_mean_ms"])
        for c, t in zip(c_clusters, t_clusters)
        if c["cpu_mean_ms"] is not None and t["cpu_mean_ms"] is not None
    ]
    cpu_telemetry = {
        "available": len(cpu_pairs) == CLUSTER_COUNT,
        "paired_cluster_delta_ms": None,
    }
    if cpu_pairs:
        deltas_cpu = [t - c for c, t in cpu_pairs]
        cpu_telemetry["paired_cluster_delta_ms"] = _mean_ci(deltas_cpu)

    return {
        "analysis_class": "M1017_PAIRED_STRENGTH",
        "analysis_utc": datetime.now(timezone.utc).isoformat(),
        "control_arm": {
            "mean_spread": control.get("mean_spread"),
            "wdl": _wdl(c_games),
            "depth2_cap_hits_game_total": _cap_hits_total(c_games),
            "game_total_decision_wall_ms_cluster_mean": wall_control_ci,
            "clusters": c_clusters,
        },
        "treatment_arm": {
            "mean_spread": treatment.get("mean_spread"),
            "wdl": _wdl(t_games),
            "depth2_cap_hits_game_total": _cap_hits_total(t_games),
            "game_total_decision_wall_ms_cluster_mean": wall_treatment_ci,
            "clusters": t_clusters,
        },
        "paired_treatment_minus_control": {
            "cluster_mean_spread_delta": delta_ci,
            "primary_pass_bar": primary_pass,
            "gate_mean_spread_delta": SPREAD_GATE_MEAN,
            "cluster_mean_game_total_decision_wall_delta_ms": wall_delta_ci,
        },
        "treatment_absolute_vs_macondo": {
            "cluster_mean_spread": treatment_abs,
            "secondary_ci_lower_gt_zero": secondary_abs_pass,
        },
        "control_absolute_vs_macondo": {
            "cluster_mean_spread": control_abs,
        },
        "mitsake_process_cpu": cpu_telemetry,
        "opponent_bot": "macondo-level5-prob",
        "search_depth2_parallel_inner_movegen_treatment_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--control", type=Path, default=EXP_DIR / "M-1017_control_results.json")
    parser.add_argument("--treatment", type=Path, default=EXP_DIR / "M-1017_treatment_results.json")
    parser.add_argument("--out-prefix", default="M-1017")
    parser.add_argument("--mark-consumed", action="store_true")
    args = parser.parse_args()
    result = analyze(args.control, args.treatment)
    json_path = EXP_DIR / f"{args.out_prefix}_analysis.json"
    md_path = EXP_DIR / f"{args.out_prefix}_analysis.md"
    json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    delta = result["paired_treatment_minus_control"]["cluster_mean_spread_delta"]
    wall_d = result["paired_treatment_minus_control"]["cluster_mean_game_total_decision_wall_delta_ms"]
    md = (
        f"# M-1017 analysis\n\n"
        f"Paired cluster spread Δ (treatment − control): **{delta['mean']:.2f}** "
        f"(95% CI [{delta['ci_lower']:.2f}, {delta['ci_upper']:.2f}], n={delta['n']}).\n\n"
        f"Primary pass bar (Δ≥{SPREAD_GATE_MEAN}, CI lower>0): **"
        f"{result['paired_treatment_minus_control']['primary_pass_bar']}**.\n\n"
        f"Game-total Mitsake decision wall cluster Δ (treatment − control): **{wall_d['mean'] / 1000:.2f} s** "
        f"(95% CI [{wall_d['ci_lower'] / 1000:.2f}, {wall_d['ci_upper'] / 1000:.2f}] s).\n"
    )
    md_path.write_text(md, encoding="utf-8")
    if args.mark_consumed:
        _mark_consumed()
    print(json.dumps(result["paired_treatment_minus_control"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())