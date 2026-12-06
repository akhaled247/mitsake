"""Single preregistered cluster analysis for M912 after integrity closure."""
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
EXPERIMENT = EXPERIMENTS / "M-912"
DATA = EXPERIMENT / "data"
PROGRESS = EXPERIMENT / "progress.jsonl"
RESERVATION = EXPERIMENTS / "M-912_seed_reservation.json"
SEEDS = list(range(20297660, 20297672))
ARMS = ("uniform_union24x4_400ms", "wide_halving_union24x4_400ms")
TREATMENT = "wide_halving_union24x4_400ms"
CONTROL = "uniform_union24x4_400ms"
MAX_ROOTS = 24
TRIALS_PER_ROOT = 4
MAX_ROOT_TRIALS = MAX_ROOTS * TRIALS_PER_ROOT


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
    quantile = float(scipy.stats.t.ppf(confidence if one_sided else (1 + confidence) / 2, n - 1))
    return {"n": n, "mean": mean, "sd": sd, "se": se,
            "lower": mean - quantile * se, "upper": mean + quantile * se,
            "confidence": confidence, "one_sided": one_sided, "df": n - 1}


def read_lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def main() -> None:
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    progress = read_lines(PROGRESS)
    if (EXPERIMENT / "analysis.json").exists() or (EXPERIMENT / "results.md").exists():
        raise FileExistsError("refusing to overwrite M912 one-shot analysis outputs")
    assert reservation["status"] == "COMPLETE_UNANALYZED"
    assert reservation["outcome_analysis_performed"] is False
    assert reservation["valid_clusters"] == len(SEEDS)
    assert [row["seed"] for row in progress] == SEEDS
    assert all(row["status"] == "INTEGRITY_PASS" and row["integrity_only"]
               and row["initial_state_pairing_valid"]
               and row["common_initial_root_states"] >= 1
               and row["initial_root_lists_match"]
               and all(arm["max_root_candidate_count"] <= MAX_ROOTS
                       for arm in row["arms"].values()) for row in progress)

    by_arm: dict[str, list[dict]] = {arm: [] for arm in ARMS}
    clusters: list[dict] = []
    hashes: dict[str, str] = {}
    for seed in SEEDS:
        arm_rows: dict[str, dict] = {}
        for arm in ARMS:
            folder = DATA / str(seed) / arm
            panel = json.loads((folder / "panel.json").read_text(encoding="utf-8"))
            process = json.loads((folder / "process_record.json").read_text(encoding="utf-8"))
            turns = read_lines(folder / "turns.jsonl")
            helpers = read_lines(folder / "helper_trace.jsonl")
            for name in ("panel.json", "turns.jsonl", "helper_trace.jsonl", "process_record.json",
                         "command.json", "stdout.log", "stderr.log"):
                path = folder / name
                hashes[str(path.relative_to(EXPERIMENT))] = sha256(path)
            assert panel["games"] == 2 and panel["truncated_games"] == 0
            assert all(not game["truncated"] for game in panel["games_detail"])
            assert sorted(game["agent_a_starts"] for game in panel["games_detail"]) == [False, True]
            games = []
            search_turns = [row for row in turns if row["agent_id"] == "search"]
            for game in panel["games_detail"]:
                decisions = [row for row in search_turns if row["game_index"] == game["index"]]
                assert len(decisions) == game["search_decisions"]
                traces = [row["search_decision_diagnostics"] for row in decisions]
                root_traces = [trace for trace in traces if trace and "candidates" in trace]
                support_counts = [trace.get("candidate_count", 0) for trace in root_traces]
                assert all(0 < count <= MAX_ROOTS for count in support_counts)
                root_records = [{"decision_index": trace.get("decision_index"),
                                 "selected_index": trace.get("selected_index"),
                                 "selected_root_id": trace.get("selected_root_id"),
                                 "cap_hit": trace.get("cap_hit"),
                                 "candidate_count": trace.get("candidate_count"),
                                 "candidates": trace.get("candidates", [])}
                                for trace in root_traces]
                games.append({
                    "index": game["index"],
                    "search_spread": game["spread_search"],
                    "search_outcome": "win" if game["spread_search"] > 0 else "loss" if game["spread_search"] < 0 else "draw",
                    "thinking_wall_ms": sum(game["full_decision_wall_ms_by_decision"]),
                    "full_game_wall_seconds": game["wall_seconds"],
                    "search_decisions": game["search_decisions"],
                    "depth2_trials_full": game["depth2_trials_full"],
                    "depth2_trials_fallback_depth1": game["depth2_trials_fallback_depth1"],
                    "depth2_cap_hits": game["depth2_cap_hits"],
                    "deadline_overruns": game["decision_deadline_overrun_count"],
                    "deadline_overrun_gt100ms": game["decision_deadline_overrun_gt100ms_count"],
                    "deadline_overrun_ms_max": game["decision_deadline_overrun_ms_max"],
                    "exact_endgame_solves": game["exact_endgame_solves"],
                    "exact_endgame_nodes": game["exact_endgame_nodes"],
                    "root_diagnostic_decisions": len(root_traces),
                    "root_support_counts": support_counts,
                    "root_candidate_count": sum(trace.get("candidate_count", 0) for trace in root_traces),
                    "root_candidate_utilities_null": sum(
                        candidate.get("mean_utility") is None
                        for trace in root_traces for candidate in trace.get("candidates", [])
                    ),
                    "root_candidate_visits": sum(
                        candidate.get("observed_trials", 0) or 0
                        for trace in root_traces for candidate in trace.get("candidates", [])
                    ),
                    "root_diagnostics": root_records,
                })
            row = {
                "seed": seed,
                "arm": arm,
                "game_spreads": [game["search_spread"] for game in games],
                "mean_spread": sum(game["search_spread"] for game in games) / 2,
                "game_thinking_wall_ms": [game["thinking_wall_ms"] for game in games],
                "mean_thinking_wall_ms": sum(game["thinking_wall_ms"] for game in games) / 2,
                "game_wall_seconds": [game["full_game_wall_seconds"] for game in games],
                "mean_game_wall_seconds": sum(game["full_game_wall_seconds"] for game in games) / 2,
                "search_outcomes": [game["search_outcome"] for game in games],
                "depth2_trials_full": sum(game["depth2_trials_full"] for game in games),
                "depth2_trials_fallback_depth1": sum(game["depth2_trials_fallback_depth1"] for game in games),
                "depth2_cap_hits": sum(game["depth2_cap_hits"] for game in games),
                "deadline_overruns": sum(game["deadline_overruns"] for game in games),
                "deadline_overruns_gt100ms": sum(game["deadline_overrun_gt100ms"] for game in games),
                "deadline_overrun_ms_max": max(game["deadline_overrun_ms_max"] for game in games),
                "exact_endgame_solves": sum(game["exact_endgame_solves"] for game in games),
                "exact_endgame_nodes": sum(game["exact_endgame_nodes"] for game in games),
                "root_diagnostic_decisions": sum(game["root_diagnostic_decisions"] for game in games),
                "root_support_counts": [n for game in games for n in game["root_support_counts"]],
                "root_candidate_count": sum(game["root_candidate_count"] for game in games),
                "root_candidate_utilities_null": sum(game["root_candidate_utilities_null"] for game in games),
                "root_candidate_visits": sum(game["root_candidate_visits"] for game in games),
                "macondo_helper_wall_seconds": sum(item["wall_seconds"] for item in helpers),
                "macondo_helper_cpu_seconds": sum(item["user_cpu_seconds"] + item["kernel_cpu_seconds"] for item in helpers),
                "panel_cpu_seconds": process["panel_process_cpu_seconds"],
                "panel_elapsed_seconds": process["elapsed_seconds"],
                "games": games,
            }
            by_arm[arm].append(row)
            arm_rows[arm] = row
        a = arm_rows[TREATMENT]
        c = arm_rows[CONTROL]
        clusters.append({
            "seed": seed,
            "mean_spread": {arm: arm_rows[arm]["mean_spread"] for arm in ARMS},
            "mean_thinking_wall_ms_per_game": {arm: arm_rows[arm]["mean_thinking_wall_ms"] for arm in ARMS},
            "wide_halving_union24x4_minus_uniform_union24x4_spread": a["mean_spread"] - c["mean_spread"],
            "wide_halving_union24x4_over_uniform_union24x4_thinking_time_ratio": a["mean_thinking_wall_ms"] / c["mean_thinking_wall_ms"],
        })

    delta = [row["wide_halving_union24x4_minus_uniform_union24x4_spread"] for row in clusters]
    time_logs = [math.log(row["wide_halving_union24x4_over_uniform_union24x4_thinking_time_ratio"]) for row in clusters]
    delta_ci = ci(delta)
    delta_lower = ci(delta, one_sided=True)["lower"]
    time_upper = math.exp(ci(time_logs, one_sided=True)["upper"])
    absolute = {arm: ci([row["mean_spread"] for row in by_arm[arm]]) for arm in ARMS}

    def totals(rows: list[dict]) -> dict:
        games = [game for row in rows for game in row["games"]]
        return {
            "mean_spread_per_game": sum(row["mean_spread"] for row in rows) / len(rows),
            "mean_thinking_wall_ms_per_game": sum(sum(row["game_thinking_wall_ms"]) for row in rows) / len(games),
            "total_thinking_wall_ms": sum(sum(row["game_thinking_wall_ms"]) for row in rows),
            "mean_full_game_wall_seconds": sum(game["full_game_wall_seconds"] for game in games) / len(games),
            "wins": sum(game["search_outcome"] == "win" for game in games),
            "draws": sum(game["search_outcome"] == "draw" for game in games),
            "losses": sum(game["search_outcome"] == "loss" for game in games),
            "full_depth2_trials": sum(row["depth2_trials_full"] for row in rows),
            "fallback_depth1_trials": sum(row["depth2_trials_fallback_depth1"] for row in rows),
            "depth2_cap_hits": sum(row["depth2_cap_hits"] for row in rows),
            "deadline_overruns": sum(row["deadline_overruns"] for row in rows),
            "deadline_overruns_gt100ms": sum(row["deadline_overruns_gt100ms"] for row in rows),
            "max_deadline_overrun_ms": max(row["deadline_overrun_ms_max"] for row in rows),
            "exact_endgame_solves": sum(row["exact_endgame_solves"] for row in rows),
            "exact_endgame_nodes": sum(row["exact_endgame_nodes"] for row in rows),
            "root_diagnostic_decisions": sum(row["root_diagnostic_decisions"] for row in rows),
            "root_support_count_min": min(min(row["root_support_counts"]) for row in rows),
            "root_support_count_median": sorted(n for row in rows for n in row["root_support_counts"])[
                len([n for row in rows for n in row["root_support_counts"]]) // 2
            ],
            "root_support_count_mean": sum(sum(row["root_support_counts"]) for row in rows)
                / sum(len(row["root_support_counts"]) for row in rows),
            "root_support_count_max": max(max(row["root_support_counts"]) for row in rows),
            "root_support_counts_over_24": sum(
                n > MAX_ROOTS for row in rows for n in row["root_support_counts"]
            ),
            "root_candidate_count": sum(row["root_candidate_count"] for row in rows),
            "root_candidate_utilities_null": sum(row["root_candidate_utilities_null"] for row in rows),
            "root_candidate_visits": sum(row["root_candidate_visits"] for row in rows),
            "macondo_helper_wall_seconds": sum(row["macondo_helper_wall_seconds"] for row in rows),
            "macondo_helper_cpu_seconds": sum(row["macondo_helper_cpu_seconds"] for row in rows),
            "panel_cpu_seconds": sum(row["panel_cpu_seconds"] for row in rows),
            "panel_elapsed_seconds": sum(row["panel_elapsed_seconds"] for row in rows),
        }

    arm_totals = {arm: totals(rows) for arm, rows in by_arm.items()}
    gates = {
        "all_12_clusters_valid": len(clusters) == len(SEEDS),
        "paired_delta_mean_at_least_plus_10": delta_ci["mean"] >= 10.0,
        "paired_delta_one_sided_95_lower_above_zero": delta_lower > 0.0,
        "treatment_absolute_mean_at_least_plus_8": absolute[TREATMENT]["mean"] >= 8.0,
        "treatment_absolute_two_sided_95_ci_lower_above_zero": absolute[TREATMENT]["lower"] > 0.0,
        "thinking_time_one_sided_95_upper_below_1_05": time_upper < 1.05,
        "all_observed_root_support_at_most_24": all(
            arm_totals[arm]["root_support_count_max"] <= MAX_ROOTS
            and arm_totals[arm]["root_support_counts_over_24"] == 0 for arm in ARMS
        ),
        "all_clusters_initial_root_lists_match": all(
            row["initial_root_lists_match"] and row["common_initial_root_states"] >= 1
            for row in progress
        ),
    }
    completed_trial_ratio = (arm_totals[TREATMENT]["full_depth2_trials"]
                             / arm_totals[CONTROL]["full_depth2_trials"])
    report = {
        "experiment_id": "M-912",
        "analysis_type": "single preregistered paired 12-cluster allocator screen on a maximum-24-root union",
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python": __import__("sys").version,
        "scipy": scipy.__version__,
        "analysis_code_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(EXPERIMENTS / "M-912_capped_union_halving_preregistration.md"),
        "source_freeze_sha256": sha256(EXPERIMENT / "source_freeze.json"),
        "valid_clusters": len(clusters),
        "paired_spread_delta_wide_halving_union24x4_minus_uniform_union24x4": {
            "observations": delta,
            "two_sided_95_t_ci": delta_ci,
            "one_sided_95_lower": delta_lower,
        },
        "absolute_spread": absolute,
        "thinking_time_ratio": {
            "log_observations": time_logs,
            "geometric_mean_wide_halving_union24x4_over_uniform_union24x4": math.exp(sum(time_logs) / len(time_logs)),
            "one_sided_95_upper_geometric_ratio": time_upper,
        },
        "completed_depth2_trial_work_ratio_treatment_over_control": completed_trial_ratio,
        "maximum_root_support": MAX_ROOTS,
        "trials_per_actual_root": TRIALS_PER_ROOT,
        "maximum_root_trial_budget_per_decision": MAX_ROOT_TRIALS,
        "arm_totals": arm_totals,
        "clusters": clusters,
        "arm_cluster_records": by_arm,
        "preregistered_screen_gates": gates,
        "all_screen_gates_pass": all(gates.values()),
        "promotion_authorized": False,
        "integrity": {"all_clusters_integrity_pass": True, "all_frozen_inputs_match": True,
                      "analysis_performed_before_this_script": False, "raw_data_file_sha256": hashes},
        "limitations": [
            "This is a one-opponent development screen on one cloud host; it cannot establish full-ladder or world-class strength.",
            "Macondo SIMMING is multithreaded and may be nondeterministic at repeated positions despite paired initial rack/bag states.",
            "The equity/score union may contain fewer than 24 distinct roots; both arms then target four trials per actual root, so realized work is below the 96-trial maximum.",
            "Passing all screen gates only justifies an independent fresh confirmation and cannot promote champion/default settings.",
        ],
    }
    (EXPERIMENT / "analysis.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# M912 results: maximum-24-root allocation at a fixed per-root budget",
        "",
        f"Analysis date: {report['analysis_timestamp_utc']}",
        f"Valid paired clusters: {len(clusters)} ({2 * len(clusters) * 2} complete games).",
        "",
        "## Paired spread effect",
        "",
        f"Wide halving minus uniform: {delta_ci['mean']:.1f} points/game, 95% t CI [{delta_ci['lower']:.1f}, {delta_ci['upper']:.1f}], one-sided 95% lower {delta_lower:.1f}.",
        "",
        "## Absolute spread and time",
        "",
        "| Arm | Mean spread | 95% t interval | Mean Mitsake decision wall (ms/game) | W-D-L |",
        "|---|---:|---:|---:|---:|",
    ]
    for arm in ARMS:
        c = absolute[arm]
        t = arm_totals[arm]
        lines.append(f"| {arm} | {c['mean']:.1f} | {c['lower']:.1f} to {c['upper']:.1f} | {t['mean_thinking_wall_ms_per_game']:.1f} | {t['wins']}-{t['draws']}-{t['losses']} |")
    lines.extend([
        "",
        f"Geometric mean treatment/control thinking-time ratio: {math.exp(sum(time_logs) / len(time_logs)):.3f}; one-sided 95% upper {time_upper:.3f}.",
        f"Completed depth-2 trial-work ratio (treatment/control): {completed_trial_ratio:.3f}. Maximum budget is 96 root trials/decision; each arm uses four trials per actual root and the same at-most-24-root candidate union.",
        "",
        "## Screen gates",
        "",
    ])
    lines.extend(f"- {'PASS' if passed else 'FAIL'}: `{name}`" for name, passed in gates.items())
    lines.extend([
        "",
        "**Decision:** " + ("All screen gates passed; this supports only a fresh independent confirmation." if all(gates.values()) else "At least one screen gate failed; do not promote this package."),
        "No champion/default change is authorized. See `analysis.json` for cluster values, per-game and per-root diagnostics, uncertainty, and raw artifact hashes.",
        "",
    ])
    (EXPERIMENT / "results.md").write_text("\n".join(lines), encoding="utf-8")
    reservation.update({
        "status": "COMPLETE_ANALYZED",
        "outcome_analysis_performed": True,
        "promotion_authorized": False,
        "analysis_report": "AI_Vault/experiments/M-912/results.md",
        "analysis_disposition": "No production promotion is authorized by this exploratory screen.",
    })
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"all_screen_gates_pass": all(gates.values()), "gates": gates,
                      "delta": report["paired_spread_delta_wide_halving_union24x4_minus_uniform_union24x4"],
                      "time_ratio": report["thinking_time_ratio"],
                      "completed_trial_work_ratio": completed_trial_ratio,
                      "report": str(EXPERIMENT / "results.md")}, indent=2))


if __name__ == "__main__":
    main()
