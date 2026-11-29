"""Frozen M768 cluster integrity, strength, and efficiency aggregation."""
from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path

from scipy.stats import t as student_t

SEEDS = tuple(range(20297304, 20297336))
ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cluster(seed: int):
    folder = EXPERIMENTS / "M-776_data" / str(seed)
    reasons = []
    record_path = folder / "process_record.json"
    if not record_path.is_file():
        return {"seed": seed, "valid": False, "invalid_reasons": ["missing_process_record"]}
    process = json.loads(record_path.read_text(encoding="utf-8"))
    panel_path = folder / "panel.json"
    turns_path = folder / "turns.jsonl"
    if process.get("status") != "COMPLETE" or process.get("experiment_id") != "M-776":
        reasons.append("cluster_process_incomplete_or_wrong_experiment")
    if (not panel_path.is_file()) or (not turns_path.is_file()):
        return {"seed": seed, "valid": False, "invalid_reasons": reasons + ["missing_panel_or_turn_trace"], "process": process}
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    turns = [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines() if line]
    helper_trace_path = folder / "direct_helper_processes.jsonl"
    try:
        helper_trace = [
            json.loads(line)
            for line in helper_trace_path.read_text(encoding="utf-8").splitlines()
            if line
        ]
    except (OSError, json.JSONDecodeError):
        helper_trace = []
    expected_helper_calls = sum(row.get("agent_id") == "macondo-simming" for row in turns)
    helper_identities = [
        (row.get("pid"), row.get("create_filetime_100ns")) for row in helper_trace
    ]
    helper_trace_valid = (
        len(helper_trace) == expected_helper_calls
        and expected_helper_calls > 0
        and len(set(helper_identities)) == len(helper_identities)
        and all(pid and created for pid, created in helper_identities)
        and all(
            row.get("returncode") == 0
            and row.get("timed_out") is False
            and row.get("cpu_limit_fired") is False
            and row.get("exit_filetime_100ns", 0) >= row.get("create_filetime_100ns", 1)
            and row.get("kernel_cpu_seconds", -1) >= 0
            and row.get("user_cpu_seconds", -1) >= 0
            for row in helper_trace
        )
    )
    if panel.get("experiment_id") != "M-776" or panel.get("seed") != seed:
        reasons.append("panel_experiment_or_seed_mismatch")
    if panel.get("games") != 2 or panel.get("scheduled_games") != 2 or panel.get("truncated_games") != 0:
        reasons.append("seat_swap_panel_incomplete")
    if not panel.get("seat_swap_pairs") or not panel.get("preserve_agent_racks"):
        reasons.append("seat_swap_or_rack_preservation_missing")
    if panel.get("lexicon") != "nwl23" or panel.get("opponent_bot") != "macondo-simming":
        reasons.append("lexicon_or_opponent_mismatch")
    if (panel.get("candidates") != 12 or panel.get("trials") != 8
            or panel.get("search_rollout_depth") != 2
            or panel.get("search_rollout_depth_ms_cap") != 6000
            or panel.get("search_exact_endgame_tile_threshold") != 6
            or panel.get("search_parallel_rollouts") is not True
            or panel.get("search_parallel_root_policy") != "legacy_fixed"
            or panel.get("search_depth2_allocator") != "uniform"):
        reasons.append("mitsake_package_mismatch")
    if process.get("macondo_helper_cpu_coverage_complete") is not True:
        reasons.append("macondo_helper_cpu_coverage_incomplete")
    if not helper_trace_valid:
        reasons.append("direct_helper_trace_integrity_failed")
    macondo_turns_in_order = [
        row for row in turns if row.get("agent_id") == "macondo-simming"
    ]
    if len(macondo_turns_in_order) != len(helper_trace):
        reasons.append("direct_helper_call_order_mapping_failed")
    outside_process_ms = []
    for turn_row, trace_row in zip(macondo_turns_in_order, helper_trace):
        decision_ms = float(turn_row.get("decision_elapsed_ms") or 0.0)
        process_ms = float(trace_row.get("wall_seconds") or 0.0) * 1000.0
        if decision_ms <= 0 or process_ms <= 0:
            reasons.append("nonpositive_decision_or_helper_wall")
        outside_process_ms.append(max(0.0, decision_ms - process_ms))
    trace_cpu = sum(
        row.get("kernel_cpu_seconds", 0.0) + row.get("user_cpu_seconds", 0.0)
        for row in helper_trace
    )
    if abs(trace_cpu - float(process.get("macondo_helper_process_cpu_seconds") or 0.0)) > 1e-9:
        reasons.append("direct_helper_cpu_aggregate_mismatch")
    if not process.get("collector_cpu_measurement_valid") or not process.get("macondo_helper_cpu_measurement_valid"):
        reasons.append("process_cpu_measurement_invalid")
    game_indices = sorted({row.get("game_index") for row in turns})
    if game_indices != [0, 1]:
        reasons.append("turn_trace_game_indices_incomplete")
    per_game = []
    for game_index in (0, 1):
        rows = [row for row in turns if row.get("game_index") == game_index]
        search_rows = [row for row in rows if row.get("agent_id") == "search"]
        macondo_rows = [row for row in rows if row.get("agent_id") == "macondo-simming"]
        if not search_rows or not macondo_rows:
            reasons.append(f"game_{game_index}_missing_agent_turns")
        if any(row.get("seed") != seed for row in rows):
            reasons.append(f"game_{game_index}_turn_seed_mismatch")
        search_wall = sum(float(row.get("decision_elapsed_ms") or 0.0) for row in search_rows)
        macondo_wall = sum(float(row.get("decision_elapsed_ms") or 0.0) for row in macondo_rows)
        if search_wall <= 0 or macondo_wall <= 0:
            reasons.append(f"game_{game_index}_nonpositive_decision_wall")
        per_game.append({
            "game_index": game_index,
            "search_decisions": len(search_rows),
            "macondo_decisions": len(macondo_rows),
            "search_decision_wall_ms": search_wall,
            "macondo_decision_wall_ms": macondo_wall,
            "decision_wall_ratio": search_wall / macondo_wall if macondo_wall else None,
            "search_spread": panel.get("games_detail", [{}])[game_index].get("spread_search"),
            "search_outcome": panel.get("games_detail", [{}])[game_index].get("outcome_a"),
        })
    for key, agent_id in (("initial_search_rack_fingerprint", "search"),
                          ("initial_opponent_rack_fingerprint", "macondo-simming")):
        per_game_values = []
        for game_index in (0, 1):
            game_rows = [row for row in turns if row.get("game_index") == game_index]
            values = {row.get(key) for row in game_rows if row.get(key)}
            if len(values) != 1:
                reasons.append(f"game_{game_index}_{agent_id}_initial_rack_fingerprint_invalid")
            per_game_values.append(next(iter(values)) if len(values) == 1 else None)
        if None not in per_game_values and per_game_values[0] != per_game_values[1]:
            reasons.append(f"{agent_id}_initial_rack_not_preserved_across_seats")
    spreads = [row["search_spread"] for row in per_game]
    if any(value is None for value in spreads):
        reasons.append("missing_game_spread")
    recorded_mean = panel.get("mean_spread")
    calculated_mean = statistics.mean(spreads) if spreads and None not in spreads else None
    if (recorded_mean is None or calculated_mean is None
            or abs(float(recorded_mean) - float(calculated_mean)) > 1e-9):
        reasons.append("panel_spread_mismatch")
    cpu_search = float(process.get("collector_process_cpu_seconds") or 0.0)
    cpu_macondo = float(process.get("macondo_helper_process_cpu_seconds") or 0.0)
    if cpu_search <= 0 or cpu_macondo <= 0:
        reasons.append("nonpositive_process_cpu")
    search_wall = sum(row["search_decision_wall_ms"] for row in per_game)
    macondo_wall = sum(row["macondo_decision_wall_ms"] for row in per_game)
    if macondo_wall <= sum(outside_process_ms):
        reasons.append("nonpositive_adjusted_macondo_wall")
    return {
        "seed": seed,
        "valid": not reasons,
        "invalid_reasons": reasons,
        "cluster_mean_spread": calculated_mean,
        "cluster_search_decision_wall_ms": search_wall,
        "cluster_macondo_decision_wall_ms": macondo_wall,
        "cluster_decision_wall_ratio": search_wall / macondo_wall if macondo_wall else None,
        "cluster_macondo_outside_process_upper_bound_ms": sum(outside_process_ms),
        "cluster_macondo_adjusted_wall_ms": max(0.0, macondo_wall - sum(outside_process_ms)),
        "cluster_adjusted_decision_wall_ratio": (
            search_wall / max(0.0, macondo_wall - sum(outside_process_ms))
            if macondo_wall > sum(outside_process_ms) else None
        ),
        "cluster_search_cpu_seconds": cpu_search,
        "cluster_macondo_cpu_seconds": cpu_macondo,
        "cluster_cpu_ratio": cpu_search / cpu_macondo if cpu_macondo else None,
        "wins": sum(row["search_outcome"] == 1.0 for row in per_game),
        "draws": sum(row["search_outcome"] == 0.5 for row in per_game),
        "losses": sum(row["search_outcome"] == 0.0 for row in per_game),
        "per_game": per_game,
        "process_record": process,
    }


def mean_t_interval(values, confidence=0.95):
    if not values:
        return None
    n = len(values)
    mean = statistics.mean(values)
    if n < 2:
        return {"n": n, "mean": mean, "lower": None, "upper": None}
    se = statistics.stdev(values) / math.sqrt(n)
    critical = float(student_t.ppf((1 + confidence) / 2, n - 1))
    return {"n": n, "mean": mean, "lower": mean - critical * se, "upper": mean + critical * se}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=EXPERIMENTS / "M-776_aggregate.json")
    args = parser.parse_args()
    rows = [cluster(seed) for seed in SEEDS]
    valid = [row for row in rows if row["valid"]]
    spreads = [row["cluster_mean_spread"] for row in valid]
    log_wall = [math.log(row["cluster_decision_wall_ratio"]) for row in valid]
    adjusted_wall = [math.log(row["cluster_adjusted_decision_wall_ratio"]) for row in valid
                     if row["cluster_adjusted_decision_wall_ratio"] is not None]
    log_cpu = [math.log(row["cluster_cpu_ratio"]) for row in valid]
    strength_ci = mean_t_interval(spreads)
    wall_ci = mean_t_interval(log_wall)
    adjusted_wall_ci = mean_t_interval(adjusted_wall)
    cpu_ci = mean_t_interval(log_cpu)
    wall_upper_one_sided = None
    if log_wall:
        if len(log_wall) >= 2:
            se = statistics.stdev(log_wall) / math.sqrt(len(log_wall))
            wall_upper_one_sided = statistics.mean(log_wall) + float(
                student_t.ppf(0.95, len(log_wall) - 1)
            ) * se
        else:
            wall_upper_one_sided = None
    adjusted_wall_upper_one_sided = None
    if adjusted_wall and len(adjusted_wall) >= 2:
        se = statistics.stdev(adjusted_wall) / math.sqrt(len(adjusted_wall))
        adjusted_wall_upper_one_sided = statistics.mean(adjusted_wall) + float(
            student_t.ppf(0.95, len(adjusted_wall) - 1)
        ) * se
    wall_ratio = math.exp(wall_ci["mean"]) if wall_ci else None
    out = {
        "experiment_id": "M-776",
        "status": "CONFIRMATION_SUMMARY" if len(valid) >= 28 else "INCONCLUSIVE_FEASIBILITY",
        "planned_clusters": len(SEEDS),
        "valid_clusters": len(valid),
        "invalid_clusters": len(rows) - len(valid),
        "cluster_rows": rows,
        "strength": {
            "paired_mean_spread_t95": strength_ci,
            "wins": sum(row["wins"] for row in valid),
            "draws": sum(row["draws"] for row in valid),
            "losses": sum(row["losses"] for row in valid),
            "criterion_pass": bool(strength_ci and strength_ci["n"] >= 28
                                    and strength_ci["mean"] >= 10.0
                                    and strength_ci["lower"] is not None
                                    and strength_ci["lower"] > 0.0),
        },
        "efficiency": {
            "decision_wall_geometric_ratio": wall_ratio,
            "log_ratio_t95": wall_ci,
            "log_ratio_one_sided_95_upper": wall_upper_one_sided,
            "ratio_one_sided_95_upper": math.exp(wall_upper_one_sided) if wall_upper_one_sided is not None else None,
            "criterion_pass": bool(wall_upper_one_sided is not None and wall_upper_one_sided < 0.0),
            "conservative_adjusted_geometric_ratio": (
                math.exp(adjusted_wall_ci["mean"]) if adjusted_wall_ci else None
            ),
            "conservative_adjusted_log_ratio_t95": adjusted_wall_ci,
            "conservative_adjusted_one_sided_95_log_upper": adjusted_wall_upper_one_sided,
            "conservative_adjusted_criterion_pass": bool(
                adjusted_wall_upper_one_sided is not None and adjusted_wall_upper_one_sided < 0.0
            ),
        },
        "secondary_cpu": {
            "geometric_ratio": math.exp(cpu_ci["mean"]) if cpu_ci else None,
            "log_ratio_t95": cpu_ci,
        },
        "combined_research_claim_pass": bool(
            len(valid) >= 28
            and strength_ci and strength_ci["mean"] >= 10.0
            and strength_ci["lower"] is not None and strength_ci["lower"] > 0.0
            and wall_upper_one_sided is not None and wall_upper_one_sided < 0.0
            and adjusted_wall_upper_one_sided is not None and adjusted_wall_upper_one_sided < 0.0
        ),
        "source_hashes": {
            "aggregator_sha256": sha256(Path(__file__)),
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": out["status"],
        "valid_clusters": len(valid),
        "spread_mean_ci": strength_ci,
        "decision_wall_geometric_ratio": wall_ratio,
        "decision_wall_ratio_upper": out["efficiency"]["ratio_one_sided_95_upper"],
        "adjusted_wall_ratio": out["efficiency"]["conservative_adjusted_geometric_ratio"],
        "adjusted_wall_upper": out["efficiency"]["conservative_adjusted_one_sided_95_log_upper"],
        "combined_pass": out["combined_research_claim_pass"],
        "out": str(args.out),
    }, indent=2))
    return 0 if len(valid) >= 28 else 1


if __name__ == "__main__":
    raise SystemExit(main())
