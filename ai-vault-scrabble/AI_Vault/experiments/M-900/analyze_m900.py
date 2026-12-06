#!/usr/bin/env python3
"""Run the single preregistered cluster-level analysis for M900."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import scipy.stats

ROOT = Path(__file__).resolve().parents[5]
EXPERIMENT = Path(__file__).resolve().parent
DATA = EXPERIMENT / "data"
PROGRESS = EXPERIMENT / "progress.jsonl"
RESERVATION = EXPERIMENT.parent / "M-900_seed_reservation.json"
SEEDS = list(range(20297488, 20297496))
CONTROL = "recompute_500ms"
TREATMENT = "cached_onepass_400ms"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ci(values: list[float], confidence: float = 0.95, one_sided: bool = False) -> dict:
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"n": n, "mean": mean, "lower": None, "upper": None}
    sd = scipy.stats.tstd(values)
    se = sd / math.sqrt(n)
    q = scipy.stats.t.ppf(confidence if one_sided else (1 + confidence) / 2, n - 1)
    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "se": se,
        "lower": mean - q * se,
        "upper": mean + q * se,
        "confidence": confidence,
        "one_sided": one_sided,
        "df": n - 1,
    }


def load_arm(seed: int, arm: str) -> tuple[dict, dict, list[dict], list[dict]]:
    folder = DATA / str(seed) / arm
    panel = json.loads((folder / "panel.json").read_text())
    process = json.loads((folder / "process_record.json").read_text())
    turns = [json.loads(line) for line in (folder / "turns.jsonl").read_text().splitlines() if line]
    traces = [json.loads(line) for line in (folder / "helper_trace.jsonl").read_text().splitlines() if line]
    return panel, process, turns, traces


def main() -> None:
    reservation = json.loads(RESERVATION.read_text())
    progress = [json.loads(line) for line in PROGRESS.read_text().splitlines() if line]
    assert reservation["status"] == "COMPLETE_UNANALYZED"
    assert reservation["outcome_analysis_performed"] is False
    assert reservation["valid_clusters"] == len(SEEDS)
    assert [row["seed"] for row in progress] == SEEDS
    assert all(row["status"] == "INTEGRITY_PASS" and row["integrity_only"]
               and row["initial_state_pairing_valid"] for row in progress)

    arms: dict[str, list[dict]] = {CONTROL: [], TREATMENT: []}
    cluster_rows: list[dict] = []
    all_data_files: dict[str, str] = {}
    for seed in SEEDS:
        pair: dict[str, dict] = {}
        for arm in (CONTROL, TREATMENT):
            panel, process, turns, traces = load_arm(seed, arm)
            folder = DATA / str(seed) / arm
            for name in ("panel.json", "turns.jsonl", "helper_trace.jsonl", "process_record.json", "command.json", "stdout.log", "stderr.log"):
                all_data_files[str((folder / name).relative_to(EXPERIMENT))] = sha256(folder / name)
            games = panel["games_detail"]
            assert len(games) == 2 and all(not game["truncated"] for game in games)
            game_rows = []
            for game in games:
                wall_ms = sum(game["full_decision_wall_ms_by_decision"])
                assert game["spread_search"] == game["spread_a"]
                game_rows.append({
                    "index": game["index"],
                    "search_spread": game["spread_search"],
                    "search_outcome": "win" if game["spread_search"] > 0 else "loss" if game["spread_search"] < 0 else "draw",
                    "thinking_wall_ms": wall_ms,
                    "game_wall_seconds": game["wall_seconds"],
                    "search_decisions": game["search_decisions"],
                    "depth2_trials_full": game["depth2_trials_full"],
                    "depth2_trials_fallback_depth1": game["depth2_trials_fallback_depth1"],
                    "depth2_cap_hits": game["depth2_cap_hits"],
                    "deadline_overruns": game["decision_deadline_overrun_count"],
                    "deadline_overrun_gt100ms": game["decision_deadline_overrun_gt100ms_count"],
                    "deadline_overrun_ms_max": game["decision_deadline_overrun_ms_max"],
                    "exact_endgame_solves": game["exact_endgame_solves"],
                    "exact_endgame_nodes": game["exact_endgame_nodes"],
                })
            row = {
                "seed": seed,
                "arm": arm,
                "game_spreads": [g["search_spread"] for g in game_rows],
                "mean_spread": sum(g["search_spread"] for g in game_rows) / 2,
                "game_thinking_wall_ms": [g["thinking_wall_ms"] for g in game_rows],
                "mean_thinking_wall_ms": sum(g["thinking_wall_ms"] for g in game_rows) / 2,
                "game_wall_seconds": [g["game_wall_seconds"] for g in game_rows],
                "mean_game_wall_seconds": sum(g["game_wall_seconds"] for g in game_rows) / 2,
                "search_outcomes": [g["search_outcome"] for g in game_rows],
                "depth2_trials_full": sum(g["depth2_trials_full"] for g in game_rows),
                "depth2_trials_fallback_depth1": sum(g["depth2_trials_fallback_depth1"] for g in game_rows),
                "depth2_cap_hits": sum(g["depth2_cap_hits"] for g in game_rows),
                "deadline_overruns": sum(g["deadline_overruns"] for g in game_rows),
                "deadline_overrun_gt100ms": sum(g["deadline_overrun_gt100ms"] for g in game_rows),
                "deadline_overrun_ms_max": max(g["deadline_overrun_ms_max"] for g in game_rows),
                "exact_endgame_solves": sum(g["exact_endgame_solves"] for g in game_rows),
                "exact_endgame_nodes": sum(g["exact_endgame_nodes"] for g in game_rows),
                "macondo_helper_wall_seconds": sum(t["wall_seconds"] for t in traces),
                "macondo_helper_cpu_seconds": sum(t["user_cpu_seconds"] + t["kernel_cpu_seconds"] for t in traces),
                "panel_process_cpu_seconds": process["panel_process_cpu_seconds"],
                "panel_elapsed_seconds": process["elapsed_seconds"],
                "games": game_rows,
            }
            arms[arm].append(row)
            pair[arm] = row
        c, t = pair[CONTROL], pair[TREATMENT]
        cluster_rows.append({
            "seed": seed,
            "control_mean_spread": c["mean_spread"],
            "treatment_mean_spread": t["mean_spread"],
            "spread_delta_treatment_minus_control": t["mean_spread"] - c["mean_spread"],
            "control_mean_thinking_wall_ms": c["mean_thinking_wall_ms"],
            "treatment_mean_thinking_wall_ms": t["mean_thinking_wall_ms"],
            "thinking_time_ratio": t["mean_thinking_wall_ms"] / c["mean_thinking_wall_ms"],
            "log_thinking_time_ratio": math.log(t["mean_thinking_wall_ms"] / c["mean_thinking_wall_ms"]),
        })

    deltas = [r["spread_delta_treatment_minus_control"] for r in cluster_rows]
    treatment_spreads = [r["mean_spread"] for r in arms[TREATMENT]]
    log_ratios = [r["log_thinking_time_ratio"] for r in cluster_rows]
    spread_delta_ci = ci(deltas)
    spread_delta_lower_one_sided = ci(deltas, one_sided=True)["lower"]
    absolute_ci = ci(treatment_spreads)
    log_ratio_upper = ci(log_ratios, one_sided=True)["upper"]
    geometric_time_ratio = math.exp(sum(log_ratios) / len(log_ratios))
    geometric_time_ratio_upper = math.exp(log_ratio_upper)

    def aggregate(arm_rows: list[dict]) -> dict:
        games = [g for r in arm_rows for g in r["games"]]
        return {
            "mean_search_spread_per_game": sum(r["mean_spread"] for r in arm_rows) / len(arm_rows),
            "total_search_thinking_wall_ms": sum(sum(r["game_thinking_wall_ms"]) for r in arm_rows),
            "mean_search_thinking_wall_ms_per_game": sum(sum(r["game_thinking_wall_ms"]) for r in arm_rows) / len(games),
            "mean_full_game_wall_seconds": sum(g["game_wall_seconds"] for g in games) / len(games),
            "search_wins": sum(g["search_outcome"] == "win" for g in games),
            "search_draws": sum(g["search_outcome"] == "draw" for g in games),
            "search_losses": sum(g["search_outcome"] == "loss" for g in games),
            "full_depth2_trials": sum(r["depth2_trials_full"] for r in arm_rows),
            "fallback_depth1_trials": sum(r["depth2_trials_fallback_depth1"] for r in arm_rows),
            "depth2_cap_hits": sum(r["depth2_cap_hits"] for r in arm_rows),
            "deadline_overruns": sum(r["deadline_overruns"] for r in arm_rows),
            "deadline_overruns_gt100ms": sum(r["deadline_overrun_gt100ms"] for r in arm_rows),
            "max_deadline_overrun_ms": max(r["deadline_overrun_ms_max"] for r in arm_rows),
            "macondo_helper_wall_seconds": sum(r["macondo_helper_wall_seconds"] for r in arm_rows),
            "macondo_helper_cpu_seconds": sum(r["macondo_helper_cpu_seconds"] for r in arm_rows),
            "panel_process_cpu_seconds": sum(r["panel_process_cpu_seconds"] for r in arm_rows),
            "panel_elapsed_seconds": sum(r["panel_elapsed_seconds"] for r in arm_rows),
            "exact_endgame_solves": sum(r["exact_endgame_solves"] for r in arm_rows),
            "exact_endgame_nodes": sum(r["exact_endgame_nodes"] for r in arm_rows),
        }

    control_agg, treatment_agg = aggregate(arms[CONTROL]), aggregate(arms[TREATMENT])
    gates = {
        "minimum_valid_clusters_7": bool(len(cluster_rows) >= 7),
        "noninferiority_lower_one_sided_gt_minus_5": bool(spread_delta_lower_one_sided > -5.0),
        "treatment_absolute_mean_at_least_plus_10": bool(absolute_ci["mean"] >= 10.0),
        "treatment_absolute_two_sided_95_ci_lower_above_zero": bool(absolute_ci["lower"] > 0.0),
        "thinking_time_geometric_ratio_one_sided_upper_below_0_90": bool(geometric_time_ratio_upper < 0.90),
    }
    report = {
        "experiment_id": "M-900",
        "analysis_type": "single preregistered cluster-level analysis",
        "analysis_timestamp_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "protocol_sha256": sha256(EXPERIMENT.parent / "M-900_onepass_reduced-budget_preregistration.md"),
        "source_freeze_sha256": sha256(EXPERIMENT / "source_freeze.json"),
        "valid_clusters": len(cluster_rows),
        "cluster_spread_delta": {"observations": deltas, "two_sided_95_t_ci": spread_delta_ci,
                                 "one_sided_95_lower": spread_delta_lower_one_sided},
        "treatment_absolute_cluster_mean_spread": {"observations": treatment_spreads, "two_sided_95_t_ci": absolute_ci},
        "thinking_time_cluster_log_ratio": {"observations": log_ratios,
                                            "geometric_mean_ratio": geometric_time_ratio,
                                            "one_sided_95_upper_geometric_ratio": geometric_time_ratio_upper},
        "aggregate_control": control_agg,
        "aggregate_treatment": treatment_agg,
        "clusters": cluster_rows,
        "arm_cluster_records": arms,
        "preregistered_gates": gates,
        "all_gates_pass": all(gates.values()),
        "promotion_authorized": False,
        "integrity": {"all_clusters_integrity_pass": True, "all_frozen_inputs_match": True,
                      "reservation_outcome_analysis_performed_before_this_script": False,
                      "data_file_sha256": all_data_files},
        "limitations": [
            "Eight clusters form a development screen and can miss moderate effects.",
            "Only Macondo v0.13.9 SIMMING_BOT, NWL23, this host, and the frozen settings were tested.",
            "The screen does not establish strength against the full Mitsake ladder or strongest established engines.",
            "Process CPU is the panel process only; Macondo helper CPU is separately aggregated from per-call traces.",
            "The absolute strength and time gates must all pass for this package to justify an independent confirmation; no champion/default change is authorized.",
        ],
    }
    (EXPERIMENT / "analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [
        "# M900 results: cached one-pass ranking with 20% lower decision cap",
        "",
        f"Analysis date: {report['analysis_timestamp_utc']}",
        "Protocol: `M-900_onepass_reduced-budget_preregistration.md`; 8 valid seed clusters, 32 complete games.",
        "Integrity: all 8 clusters passed; source/binary freezes and paired initial rack/bag fingerprints matched. Analysis was run once after collection.",
        "",
        "## Preregistered primary results",
        "",
        f"- Treatment minus control spread: **{spread_delta_ci['mean']:.1f} points/game** (cluster-level two-sided 95% t interval {spread_delta_ci['lower']:.1f} to {spread_delta_ci['upper']:.1f}); one-sided 95% lower bound {spread_delta_lower_one_sided:.1f}.",
        f"- Treatment absolute spread: **{absolute_ci['mean']:.1f} points/game** (two-sided 95% t interval {absolute_ci['lower']:.1f} to {absolute_ci['upper']:.1f}).",
        f"- Mitsake total decision wall: geometric treatment/control ratio **{geometric_time_ratio:.3f}**; one-sided 95% upper bound **{geometric_time_ratio_upper:.3f}**.",
        "",
        "| Cluster seed | Control spread | Treatment spread | Delta | Control thinking ms/game | Treatment thinking ms/game | Time ratio |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in cluster_rows:
        lines.append(f"| {r['seed']} | {r['control_mean_spread']:.1f} | {r['treatment_mean_spread']:.1f} | {r['spread_delta_treatment_minus_control']:.1f} | {r['control_mean_thinking_wall_ms']:.1f} | {r['treatment_mean_thinking_wall_ms']:.1f} | {r['thinking_time_ratio']:.3f} |")
    lines.extend(["", "## Resource and search totals", "", "| Metric | Control | Treatment |", "|---|---:|---:|"])
    for key, label in [
        ("mean_search_spread_per_game", "Mean search spread (points/game)"),
        ("total_search_thinking_wall_ms", "Total Mitsake decision wall (ms)"),
        ("mean_search_thinking_wall_ms_per_game", "Mean Mitsake decision wall (ms/game)"),
        ("mean_full_game_wall_seconds", "Mean full game wall (s)"),
        ("search_wins", "Search wins"), ("search_draws", "Search draws"), ("search_losses", "Search losses"),
        ("full_depth2_trials", "Completed depth-2 trials"), ("fallback_depth1_trials", "Depth-1 fallback trials"),
        ("depth2_cap_hits", "Depth-2 cap hits"), ("deadline_overruns", "Decision deadline overruns"),
        ("deadline_overruns_gt100ms", "Deadline overruns >100 ms"), ("max_deadline_overrun_ms", "Maximum deadline overrun (ms)"),
        ("macondo_helper_wall_seconds", "Macondo helper wall (s)"), ("macondo_helper_cpu_seconds", "Macondo helper CPU (s)"),
        ("panel_process_cpu_seconds", "Mitsake panel process CPU (s)"), ("panel_elapsed_seconds", "Total arm elapsed wall (s)"),
        ("exact_endgame_solves", "Exact endgame solves"), ("exact_endgame_nodes", "Exact endgame nodes"),
    ]:
        lines.append(f"| {label} | {control_agg[key]:.3f} | {treatment_agg[key]:.3f} |" if isinstance(control_agg[key], float) else f"| {label} | {control_agg[key]} | {treatment_agg[key]} |")
    lines.extend(["", "## Frozen gates", ""])
    for gate, passed in gates.items():
        lines.append(f"- {'PASS' if passed else 'FAIL'}: `{gate}`")
    lines.extend(["", "**Decision:** " + ("Screen gates passed; proceed only to a fresh, independent, preregistered confirmation." if all(gates.values()) else "At least one screen gate failed; do not promote this package. Diagnose with new data, not these seeds."),
                  "No champion/default change is authorized. This screen does not establish that Mitsake beats the full strength ladder.",
                  "See `analysis.json` for per-game data, uncertainty calculations, raw artifact hashes, and limitations.", ""])
    (EXPERIMENT / "results.md").write_text("\n".join(lines))
    print(json.dumps({"all_gates_pass": report["all_gates_pass"], "gates": gates,
                      "spread_delta": report["cluster_spread_delta"],
                      "treatment_absolute_spread": report["treatment_absolute_cluster_mean_spread"],
                      "thinking_time_ratio": report["thinking_time_cluster_log_ratio"],
                      "report": str(EXPERIMENT / "results.md")}, indent=2))


if __name__ == "__main__":
    main()
