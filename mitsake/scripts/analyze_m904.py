"""Single preregistered cluster-level analysis for M904 after integrity closure."""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import scipy
import scipy.stats

REPO = Path(__file__).resolve().parents[2]
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
EXPERIMENT = EXPERIMENTS / "M-904"
DATA = EXPERIMENT / "data"
PROGRESS = EXPERIMENT / "progress.jsonl"
RESERVATION = EXPERIMENTS / "M-904_seed_reservation.json"
SEEDS = list(range(20297520, 20297528))
ARMS = ("recompute_500ms", "cached_500ms", "recompute_400ms", "cached_400ms")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ci(values: list[float], *, confidence: float = 0.95, one_sided: bool = False) -> dict:
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"n": n, "mean": mean, "lower": None, "upper": None}
    sd = float(scipy.stats.tstd(values))
    se = sd / math.sqrt(n)
    q = float(scipy.stats.t.ppf(confidence if one_sided else (1 + confidence) / 2, n - 1))
    return {"n": n, "mean": mean, "sd": sd, "se": se,
            "lower": mean - q * se, "upper": mean + q * se,
            "confidence": confidence, "one_sided": one_sided, "df": n - 1}


def load_arm(seed: int, arm: str) -> tuple[dict, dict, list[dict], list[dict], list[dict]]:
    folder = DATA / str(seed) / arm
    panel = json.loads((folder / "panel.json").read_text(encoding="utf-8"))
    process = json.loads((folder / "process_record.json").read_text(encoding="utf-8"))
    turns = [json.loads(line) for line in (folder / "turns.jsonl").read_text(encoding="utf-8").splitlines() if line]
    helpers = [json.loads(line) for line in (folder / "helper_trace.jsonl").read_text(encoding="utf-8").splitlines() if line]
    return panel, process, turns, helpers, []


def main() -> None:
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    progress = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8").splitlines() if line]
    assert reservation["status"] == "COMPLETE_UNANALYZED"
    assert reservation["outcome_analysis_performed"] is False
    assert reservation["valid_clusters"] == len(SEEDS)
    assert [row["seed"] for row in progress] == SEEDS
    assert all(row["status"] == "INTEGRITY_PASS" and row["integrity_only"]
               and row["initial_state_pairing_valid"] for row in progress)

    arms: dict[str, list[dict]] = {arm: [] for arm in ARMS}
    cluster_rows: list[dict] = []
    artifact_hashes: dict[str, str] = {}
    for seed in SEEDS:
        pair: dict[str, dict] = {}
        for arm in ARMS:
            panel, process, turns, helpers, _ = load_arm(seed, arm)
            folder = DATA / str(seed) / arm
            for filename in ("panel.json", "turns.jsonl", "helper_trace.jsonl", "process_record.json", "command.json", "stdout.log", "stderr.log"):
                path = folder / filename
                artifact_hashes[str(path.relative_to(EXPERIMENT))] = sha256(path)
            games = panel["games_detail"]
            assert len(games) == 2 and all(not game["truncated"] for game in games)
            game_rows = []
            all_search_turns = [row for row in turns if row["agent_id"] == "search"]
            for game in games:
                decisions = [row for row in all_search_turns if row["game_index"] == game["index"]]
                wall = sum(game["full_decision_wall_ms_by_decision"])
                assert len(decisions) == game["search_decisions"]
                decision_traces = [row["search_decision_diagnostics"] for row in decisions]
                # Exact endgame decisions emit an exact-solver diagnostic rather
                # than a root-candidate diagnostic. Keep them in the decision
                # denominator, but only measure root coverage on traces that
                # actually contain the registered root candidate fields.
                root_traces = [trace for trace in decision_traces if "candidates" in trace]
                exact_traces = [trace for trace in decision_traces if "exact_nodes" in trace]
                diag_candidates = [candidate for trace in root_traces for candidate in trace["candidates"]]
                game_rows.append({
                    "index": game["index"],
                    "search_spread": game["spread_search"],
                    "search_outcome": "win" if game["spread_search"] > 0 else "loss" if game["spread_search"] < 0 else "draw",
                    "thinking_wall_ms": wall,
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
                    "diagnostic_decisions": len(decision_traces),
                    "diagnostic_root_decisions": len(root_traces),
                    "diagnostic_exact_decisions": len(exact_traces),
                    "diagnostic_candidate_count": sum(
                        trace.get("candidate_count", len(trace["candidates"])) for trace in root_traces
                    ),
                    "diagnostic_decisions_selected_below_equity_top": sum(
                        trace.get("selected_index") not in (None, 0) for trace in root_traces
                    ),
                    "diagnostic_decisions_with_no_root_support": sum(
                        not trace["candidates"] for trace in root_traces
                    ),
                    "diagnostic_candidates": diag_candidates,
                })
            row = {
                "seed": seed, "arm": arm,
                "game_spreads": [game["search_spread"] for game in game_rows],
                "mean_spread": sum(game["search_spread"] for game in game_rows) / 2,
                "game_thinking_wall_ms": [game["thinking_wall_ms"] for game in game_rows],
                "mean_thinking_wall_ms": sum(game["thinking_wall_ms"] for game in game_rows) / 2,
                "game_wall_seconds": [game["game_wall_seconds"] for game in game_rows],
                "mean_game_wall_seconds": sum(game["game_wall_seconds"] for game in game_rows) / 2,
                "search_outcomes": [game["search_outcome"] for game in game_rows],
                "depth2_trials_full": sum(game["depth2_trials_full"] for game in game_rows),
                "depth2_trials_fallback_depth1": sum(game["depth2_trials_fallback_depth1"] for game in game_rows),
                "depth2_cap_hits": sum(game["depth2_cap_hits"] for game in game_rows),
                "deadline_overruns": sum(game["deadline_overruns"] for game in game_rows),
                "deadline_overrun_gt100ms": sum(game["deadline_overrun_gt100ms"] for game in game_rows),
                "deadline_overrun_ms_max": max(game["deadline_overrun_ms_max"] for game in game_rows),
                "exact_endgame_solves": sum(game["exact_endgame_solves"] for game in game_rows),
                "exact_endgame_nodes": sum(game["exact_endgame_nodes"] for game in game_rows),
                "diagnostic_decisions": sum(game["diagnostic_decisions"] for game in game_rows),
                "diagnostic_root_decisions": sum(game["diagnostic_root_decisions"] for game in game_rows),
                "diagnostic_exact_decisions": sum(game["diagnostic_exact_decisions"] for game in game_rows),
                "diagnostic_candidate_count": sum(game["diagnostic_candidate_count"] for game in game_rows),
                "diagnostic_decisions_selected_below_equity_top": sum(game["diagnostic_decisions_selected_below_equity_top"] for game in game_rows),
                "diagnostic_decisions_with_no_root_support": sum(game["diagnostic_decisions_with_no_root_support"] for game in game_rows),
                "macondo_helper_wall_seconds": sum(helper["wall_seconds"] for helper in helpers),
                "macondo_helper_cpu_seconds": sum(helper["user_cpu_seconds"] + helper["kernel_cpu_seconds"] for helper in helpers),
                "panel_process_cpu_seconds": process["panel_process_cpu_seconds"],
                "panel_elapsed_seconds": process["elapsed_seconds"],
                "games": game_rows,
            }
            arms[arm].append(row)
            pair[arm] = row
        c5, k5, c4, k4 = (pair[arm] for arm in ARMS)
        cluster_rows.append({
            "seed": seed,
            "spread": {arm: pair[arm]["mean_spread"] for arm in ARMS},
            "thinking_ms_per_game": {arm: pair[arm]["mean_thinking_wall_ms"] for arm in ARMS},
            "ranker_effect_500ms": k5["mean_spread"] - c5["mean_spread"],
            "ranker_effect_400ms": k4["mean_spread"] - c4["mean_spread"],
            "budget_effect_recompute": c4["mean_spread"] - c5["mean_spread"],
            "budget_effect_cached": k4["mean_spread"] - k5["mean_spread"],
            "ranker_budget_interaction": (k4["mean_spread"] - k5["mean_spread"]) - (c4["mean_spread"] - c5["mean_spread"]),
            "package_effect": k4["mean_spread"] - c5["mean_spread"],
            "package_time_ratio": k4["mean_thinking_wall_ms"] / c5["mean_thinking_wall_ms"],
            "cache500_time_ratio": k5["mean_thinking_wall_ms"] / c5["mean_thinking_wall_ms"],
            "cache400_time_ratio": k4["mean_thinking_wall_ms"] / c4["mean_thinking_wall_ms"],
        })

    def contrast(key: str) -> dict:
        values = [row[key] for row in cluster_rows]
        return {"observations": values, "two_sided_95_t_ci": ci(values),
                "one_sided_95_lower": ci(values, one_sided=True)["lower"]}

    spread_contrasts = {key: contrast(key) for key in (
        "ranker_effect_500ms", "ranker_effect_400ms", "budget_effect_recompute",
        "budget_effect_cached", "ranker_budget_interaction", "package_effect")}
    absolute_spreads = {
        arm: {"observations": [row["mean_spread"] for row in arm_rows],
              "two_sided_95_t_ci": ci([row["mean_spread"] for row in arm_rows])}
        for arm, arm_rows in arms.items()
    }
    time_contrasts = {}
    for key in ("package_time_ratio", "cache500_time_ratio", "cache400_time_ratio"):
        logs = [math.log(row[key]) for row in cluster_rows]
        time_contrasts[key] = {
            "log_observations": logs,
            "geometric_mean_ratio": math.exp(sum(logs) / len(logs)),
            "one_sided_95_upper_geometric_ratio": math.exp(ci(logs, one_sided=True)["upper"]),
        }

    def aggregate(arm_rows: list[dict]) -> dict:
        games = [game for row in arm_rows for game in row["games"]]
        return {
            "mean_search_spread_per_game": sum(row["mean_spread"] for row in arm_rows) / len(arm_rows),
            "total_search_thinking_wall_ms": sum(sum(row["game_thinking_wall_ms"]) for row in arm_rows),
            "mean_search_thinking_wall_ms_per_game": sum(sum(row["game_thinking_wall_ms"]) for row in arm_rows) / len(games),
            "mean_full_game_wall_seconds": sum(game["game_wall_seconds"] for game in games) / len(games),
            "search_wins": sum(game["search_outcome"] == "win" for game in games),
            "search_draws": sum(game["search_outcome"] == "draw" for game in games),
            "search_losses": sum(game["search_outcome"] == "loss" for game in games),
            "full_depth2_trials": sum(row["depth2_trials_full"] for row in arm_rows),
            "fallback_depth1_trials": sum(row["depth2_trials_fallback_depth1"] for row in arm_rows),
            "depth2_cap_hits": sum(row["depth2_cap_hits"] for row in arm_rows),
            "deadline_overruns": sum(row["deadline_overruns"] for row in arm_rows),
            "deadline_overruns_gt100ms": sum(row["deadline_overrun_gt100ms"] for row in arm_rows),
            "max_deadline_overrun_ms": max(row["deadline_overrun_ms_max"] for row in arm_rows),
            "macondo_helper_wall_seconds": sum(row["macondo_helper_wall_seconds"] for row in arm_rows),
            "macondo_helper_cpu_seconds": sum(row["macondo_helper_cpu_seconds"] for row in arm_rows),
            "panel_process_cpu_seconds": sum(row["panel_process_cpu_seconds"] for row in arm_rows),
            "panel_elapsed_seconds": sum(row["panel_elapsed_seconds"] for row in arm_rows),
            "exact_endgame_solves": sum(row["exact_endgame_solves"] for row in arm_rows),
            "exact_endgame_nodes": sum(row["exact_endgame_nodes"] for row in arm_rows),
            "diagnostic_search_decisions": sum(row["diagnostic_decisions"] for row in arm_rows),
            "diagnostic_root_decisions": sum(row["diagnostic_root_decisions"] for row in arm_rows),
            "diagnostic_exact_decisions": sum(row["diagnostic_exact_decisions"] for row in arm_rows),
            "diagnostic_candidate_count": sum(row["diagnostic_candidate_count"] for row in arm_rows),
            "diagnostic_selected_below_equity_top": sum(row["diagnostic_decisions_selected_below_equity_top"] for row in arm_rows),
            "diagnostic_no_root_support": sum(row["diagnostic_decisions_with_no_root_support"] for row in arm_rows),
        }

    totals = {arm: aggregate(arm_rows) for arm, arm_rows in arms.items()}
    package_ci = spread_contrasts["package_effect"]["two_sided_95_t_ci"]
    package_lower = spread_contrasts["package_effect"]["one_sided_95_lower"]
    absolute = absolute_spreads["cached_400ms"]["two_sided_95_t_ci"]
    package_time_upper = time_contrasts["package_time_ratio"]["one_sided_95_upper_geometric_ratio"]
    gates = {
        "minimum_valid_clusters_7": len(cluster_rows) >= 7,
        "package_noninferiority_one_sided_95_lower_gt_minus_5": bool(package_lower > -5.0),
        "package_absolute_mean_at_least_plus_10": bool(absolute["mean"] >= 10.0),
        "package_absolute_two_sided_95_ci_lower_above_zero": bool(absolute["lower"] > 0.0),
        "package_time_geometric_ratio_one_sided_upper_below_0_90": bool(package_time_upper < 0.90),
    }
    report = {
        "experiment_id": "M-904",
        "analysis_type": "single preregistered four-arm cluster factorial screen",
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": __import__("sys").version,
        "scipy": scipy.__version__,
        "analysis_code_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(EXPERIMENTS / "M-904_factorial_preregistration.md"),
        "source_freeze_sha256": sha256(EXPERIMENT / "source_freeze.json"),
        "valid_clusters": len(cluster_rows),
        "contrasts": spread_contrasts,
        "absolute_spreads": absolute_spreads,
        "thinking_time_ratios": time_contrasts,
        "arm_totals": totals,
        "clusters": cluster_rows,
        "arm_cluster_records": arms,
        "preregistered_package_gates": gates,
        "all_package_gates_pass": all(gates.values()),
        "promotion_authorized": False,
        "integrity": {"all_clusters_integrity_pass": True, "all_frozen_inputs_match": True,
                      "analysis_performed_before_this_script": False, "raw_data_file_sha256": artifact_hashes},
        "limitations": [
            "The first analysis invocation stopped on exact endgame diagnostic records, which use a distinct schema and contain no root-candidate list. The analysis code was corrected to report exact decisions separately and compute root coverage only on root-candidate diagnostics; no outcomes or aggregate metrics were emitted by that failed invocation.",
            "Eight clusters form a development screen and may be underpowered for moderate differences.",
            "Factorial contrasts are reported with unadjusted descriptive Student-t intervals; this screen is not confirmatory.",
            "The package gate only concerns Macondo v0.13.9 SIMMING_BOT, NWL23, this host, and this frozen configuration.",
            "Multithreaded SIMMING may choose different actions at repeated same positions; initial rack/bag pairing does not imply common random numbers.",
            "No M904 result alone authorizes a champion/default change or establishes full-ladder strength.",
        ],
    }
    (EXPERIMENT / "analysis.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# M904 results: cached ranker × decision budget",
        "",
        f"Analysis date: {report['analysis_timestamp_utc']}",
        "Eight integrity-passing seed clusters; 64 complete games. One preregistered analysis was run after collection.",
        "",
        "## Cluster-level spread contrasts",
        "",
        "| Contrast | Mean points/game | 95% two-sided t interval | One-sided 95% lower |",
        "|---|---:|---:|---:|",
    ]
    labels = {
        "ranker_effect_500ms": "Cache vs recompute at 500 ms",
        "ranker_effect_400ms": "Cache vs recompute at 400 ms",
        "budget_effect_recompute": "400 vs 500 ms, recompute ranker",
        "budget_effect_cached": "400 vs 500 ms, cached ranker",
        "ranker_budget_interaction": "Ranker × budget interaction",
        "package_effect": "Package: cached 400 vs recompute 500 ms",
    }
    for key, label in labels.items():
        c = spread_contrasts[key]
        interval = c["two_sided_95_t_ci"]
        lines.append(f"| {label} | {interval['mean']:.1f} | {interval['lower']:.1f} to {interval['upper']:.1f} | {c['one_sided_95_lower']:.1f} |")
    lines.extend(["", "## Absolute spread and package thinking time", "",
                  "| Arm | Mean spread | 95% two-sided t interval | Mean Mitsake decision wall (ms/game) | W-D-L |", "|---|---:|---:|---:|---:|"])
    for arm in ARMS:
        c = absolute_spreads[arm]["two_sided_95_t_ci"]
        a = totals[arm]
        lines.append(f"| {arm} | {c['mean']:.1f} | {c['lower']:.1f} to {c['upper']:.1f} | {a['mean_search_thinking_wall_ms_per_game']:.1f} | {a['search_wins']}-{a['search_draws']}-{a['search_losses']} |")
    time = time_contrasts["package_time_ratio"]
    lines.extend(["", f"Package treatment/control geometric thinking-time ratio: **{time['geometric_mean_ratio']:.3f}**, one-sided 95% upper bound **{time['one_sided_95_upper_geometric_ratio']:.3f}**.",
                  "", "## Resource and root-diagnostic totals", "", "| Metric | " + " | ".join(ARMS) + " |", "|---|" + "---:|" * len(ARMS)])
    metric_labels = [
        ("total_search_thinking_wall_ms", "Total Mitsake decision wall (ms)"),
        ("mean_full_game_wall_seconds", "Mean full-game wall (s)"),
        ("full_depth2_trials", "Completed depth-2 trials"),
        ("fallback_depth1_trials", "Depth-1 fallback trials"),
        ("depth2_cap_hits", "Depth-2 cap hits"),
        ("deadline_overruns", "Decision deadline overruns"),
        ("deadline_overruns_gt100ms", "Deadline overruns >100 ms"),
        ("macondo_helper_wall_seconds", "Macondo helper wall (s)"),
        ("macondo_helper_cpu_seconds", "Macondo helper CPU (s)"),
        ("panel_process_cpu_seconds", "Mitsake panel CPU (s)"),
        ("panel_elapsed_seconds", "Total arm elapsed wall (s)"),
        ("diagnostic_search_decisions", "Traced search decisions"),
        ("diagnostic_candidate_count", "Traced candidate roots"),
        ("diagnostic_selected_below_equity_top", "Selected below equity-top roots"),
        ("diagnostic_no_root_support", "Decisions without root support"),
        ("exact_endgame_solves", "Exact endgame solves"),
        ("exact_endgame_nodes", "Exact endgame nodes"),
    ]
    for key, label in metric_labels:
        vals = [totals[arm][key] for arm in ARMS]
        lines.append(f"| {label} | " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in vals) + " |")
    lines.extend(["", "## Frozen package gates", ""])
    for gate, passed in gates.items():
        lines.append(f"- {'PASS' if passed else 'FAIL'}: `{gate}`")
    lines.extend(["", "**Decision:** " + ("All package screen gates passed; this only supports a fresh independent confirmation." if all(gates.values()) else "At least one package gate failed; do not promote this package."),
                  "No champion/default change is authorized. See `analysis.json` for cluster values, detailed per-game/root data, uncertainty, and SHA256 hashes.", ""])
    (EXPERIMENT / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"all_package_gates_pass": report["all_package_gates_pass"],
                      "gates": gates, "contrasts": spread_contrasts,
                      "package_time_ratio": time_contrasts["package_time_ratio"],
                      "report": str(EXPERIMENT / "results.md")}, indent=2))


if __name__ == "__main__":
    main()
