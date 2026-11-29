"""One-shot, preregistered M779 paired strength and cost aggregation."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

from scipy.stats import t as student_t

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = tuple(range(20297364, 20297392))
ARMS = ("spread", "empirical_win_prob")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def mean_interval(values: list[float], two_sided: bool = True) -> dict | None:
    if not values:
        return None
    mean = statistics.mean(values)
    n = len(values)
    if n < 2:
        return {"n": n, "mean": mean, "lower": None, "upper": None}
    se = statistics.stdev(values) / math.sqrt(n)
    q = (1 + 0.95) / 2 if two_sided else 0.95
    crit = float(student_t.ppf(q, n - 1))
    return {"n": n, "mean": mean, "lower": mean - crit * se, "upper": mean + crit * se}


def validate_arm(seed: int, arm: str) -> dict:
    folder = EXP / "M-779_data" / str(seed) / arm
    errors: list[str] = []
    process_path, panel_path = folder / "process_record.json", folder / "panel.json"
    turns_path, trace_path = folder / "turns.jsonl", folder / "direct_helper_processes.jsonl"
    if not all(path.is_file() for path in (process_path, panel_path, turns_path, trace_path)):
        return {"valid": False, "errors": ["missing_arm_artifact"], "seed": seed, "arm": arm}
    process, panel = json.loads(process_path.read_text(encoding="utf-8")), json.loads(panel_path.read_text(encoding="utf-8"))
    turns, traces = load_jsonl(turns_path), load_jsonl(trace_path)
    if process.get("integrity_status") != "INTEGRITY_PASS":
        errors.append("runner_arm_integrity_not_pass")
    if panel.get("experiment_id") != f"M-779-{arm}" or panel.get("seed") != seed:
        errors.append("panel_identity_mismatch")
    if panel.get("games") != 2 or panel.get("scheduled_games") != 2 or panel.get("truncated_games") != 0:
        errors.append("panel_game_count_mismatch")
    if not panel.get("seat_swap_pairs") or not panel.get("preserve_agent_racks"):
        errors.append("seat_swap_or_rack_preservation_missing")
    expected_fields = {
        "lexicon": "nwl23", "opponent_bot": "macondo-simming", "candidates": 12,
        "trials": 8, "search_rollout_depth": 2, "search_rollout_depth_ms_cap": 6000,
        "search_candidate_pool": "equity_score_union", "search_parallel_rollouts": True,
        "search_parallel_root_policy": "legacy_fixed", "search_depth2_allocator": "uniform",
        "search_exact_endgame_tile_threshold": 6, "search_depth2_objective": arm,
    }
    if any(panel.get(key) != value for key, value in expected_fields.items()):
        errors.append("frozen_panel_configuration_mismatch")
    expected_calls = sum(row.get("agent_id") == "macondo-simming" for row in turns)
    ids = [(row.get("pid"), row.get("create_filetime_100ns")) for row in traces]
    trace_valid = (
        expected_calls > 0 and len(traces) == expected_calls
        and len(set(ids)) == len(ids) and all(pid and created for pid, created in ids)
        and all(row.get("returncode") == 0 and row.get("timed_out") is False
                and row.get("cpu_limit_fired") is False
                and row.get("exit_filetime_100ns", 0) >= row.get("create_filetime_100ns", 1)
                and row.get("kernel_cpu_seconds", -1) >= 0
                and row.get("user_cpu_seconds", -1) >= 0 for row in traces)
    )
    if not trace_valid or process.get("expected_helper_calls") != expected_calls:
        errors.append("direct_helper_trace_coverage_invalid")
    if len({row.get("game_index") for row in turns}) != 2 or any(row.get("seed") != seed for row in turns):
        errors.append("turn_trace_seed_or_game_indices_invalid")
    game_details = panel.get("games_detail", [])
    if len(game_details) != 2 or sorted(row.get("index") for row in game_details) != [0, 1]:
        errors.append("game_detail_rows_invalid")
    for index in (0, 1):
        rows = [row for row in turns if row.get("game_index") == index]
        if not any(row.get("agent_id") == "search" for row in rows) or not any(row.get("agent_id") == "macondo-simming" for row in rows):
            errors.append(f"game_{index}_missing_agent_trace")
    for key in ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint", "initial_remaining_bag_fingerprint"):
        for index in (0, 1):
            vals = {row.get(key) for row in turns if row.get("game_index") == index and row.get(key)}
            if len(vals) != 1:
                errors.append(f"game_{index}_{key}_invalid")

    helper_wall_overhead: list[float] = []
    macondo_turns = [row for row in turns if row.get("agent_id") == "macondo-simming"]
    if len(macondo_turns) == len(traces):
        for turn, trace in zip(macondo_turns, traces):
            decision_ms = float(turn.get("decision_elapsed_ms") or 0)
            helper_ms = float(trace.get("wall_seconds") or 0) * 1000
            if decision_ms <= 0 or helper_ms <= 0:
                errors.append("nonpositive_decision_or_helper_wall")
            helper_wall_overhead.append(max(0.0, decision_ms - helper_ms))
    else:
        errors.append("helper_call_order_mapping_invalid")

    games = []
    for detail in game_details if len(game_details) == 2 else []:
        index = detail["index"]
        game_turns = [row for row in turns if row.get("game_index") == index]
        search_wall = sum(float(row.get("decision_elapsed_ms") or 0) for row in game_turns if row.get("agent_id") == "search")
        macondo_wall = sum(float(row.get("decision_elapsed_ms") or 0) for row in game_turns if row.get("agent_id") == "macondo-simming")
        games.append({"index": index, "spread": detail.get("spread_search"), "outcome": detail.get("outcome_a"),
                      "search_wall_ms": search_wall, "macondo_wall_ms": macondo_wall})
    if len(games) != 2 or any(g.get("spread") is None or g.get("outcome") not in (0.0, 0.5, 1.0) for g in games):
        errors.append("missing_game_outcomes")
    search_wall = sum(g["search_wall_ms"] for g in games)
    macondo_wall = sum(g["macondo_wall_ms"] for g in games)
    adjusted_macondo_wall = macondo_wall - sum(helper_wall_overhead)
    helper_cpu = sum(float(row.get("kernel_cpu_seconds", 0)) + float(row.get("user_cpu_seconds", 0)) for row in traces)
    collector_cpu = float(process.get("collector_cpu_seconds") or 0)
    if search_wall <= 0 or macondo_wall <= 0 or adjusted_macondo_wall <= 0 or helper_cpu <= 0 or collector_cpu <= 0:
        errors.append("nonpositive_wall_or_cpu_measurement")
    return {
        "seed": seed, "arm": arm, "valid": not errors, "errors": errors, "games": games,
        "mean_spread": statistics.mean([g["spread"] for g in games]) if len(games) == 2 and all(g["spread"] is not None for g in games) else None,
        "wins": sum(g["outcome"] == 1.0 for g in games), "draws": sum(g["outcome"] == 0.5 for g in games),
        "losses": sum(g["outcome"] == 0.0 for g in games), "search_wall_ms": search_wall,
        "macondo_wall_ms": macondo_wall, "adjusted_macondo_wall_ms": adjusted_macondo_wall,
        "search_to_macondo_wall_ratio": search_wall / macondo_wall if macondo_wall else None,
        "search_to_adjusted_wall_ratio": search_wall / adjusted_macondo_wall if adjusted_macondo_wall else None,
        "search_cpu_seconds": collector_cpu, "macondo_cpu_seconds": helper_cpu,
        "cpu_ratio": collector_cpu / helper_cpu if helper_cpu else None,
        "process_record_sha256": sha256(process_path), "panel_sha256": sha256(panel_path),
    }


def cluster(seed: int) -> dict:
    path = EXP / "M-779_data" / str(seed) / "process_record.json"
    if not path.is_file():
        return {"seed": seed, "valid": False, "errors": ["missing_cluster_record"]}
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("experiment_id") != "M-779" or record.get("status") != "INTEGRITY_PASS":
        return {"seed": seed, "valid": False, "errors": ["cluster_integrity_not_pass"]}
    arms = {arm: validate_arm(seed, arm) for arm in ARMS}
    errors = [f"{arm}:{err}" for arm, row in arms.items() for err in row["errors"]]
    turns_by_arm = {}
    for arm in ARMS:
        turns_by_arm[arm] = load_jsonl(EXP / "M-779_data" / str(seed) / arm / "turns.jsonl")
    for game_index in (0, 1):
        for key in ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint", "initial_remaining_bag_fingerprint"):
            values = []
            for arm in ARMS:
                unique = {row.get(key) for row in turns_by_arm[arm] if row.get("game_index") == game_index and row.get(key)}
                values.append(next(iter(unique)) if len(unique) == 1 else None)
            if None in values or values[0] != values[1]:
                errors.append(f"cross_arm_game_{game_index}_{key}_mismatch")
    delta = arms["empirical_win_prob"]["mean_spread"] - arms["spread"]["mean_spread"] if all(arms[a]["mean_spread"] is not None for a in ARMS) else None
    return {"seed": seed, "valid": not errors, "errors": errors, "treatment_minus_control_spread": delta,
            "arms": arms, "record_sha256": sha256(path)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=EXP / "M-779_aggregate.json")
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing second aggregate or overwrite: {args.out}")
    freeze = json.loads((EXP / "M-779_source_freeze_02.json").read_text(encoding="utf-8"))
    for relative, expected in freeze["source_hashes"].items():
        if sha256(REPO / relative) != expected:
            raise SystemExit(f"source changed since M779 freeze: {relative}")
    progress_path = EXP / "M-779_collection_progress.jsonl"
    progress = load_jsonl(progress_path) if progress_path.exists() else []
    rows = [cluster(seed) for seed in SEEDS]
    valid = [row for row in rows if row["valid"]]
    if len(valid) < 24:
        raise SystemExit(f"registered minimum is 24 integrity-valid clusters; found {len(valid)}; no aggregate written")
    if not any(row.get("event") in ("ALL_CLUSTERS_COMPLETED", "STOP_TOTAL_WALL_BOUND", "STOP_FIRST_INTEGRITY_FAILURE") for row in progress):
        raise SystemExit("collection stop/completion event missing; refusing to inspect outcomes")

    paired = [row["treatment_minus_control_spread"] for row in valid]
    treatment = [row["arms"]["empirical_win_prob"] for row in valid]
    treatment_spread = [arm["mean_spread"] for arm in treatment]
    control_spread = [row["arms"]["spread"]["mean_spread"] for row in valid]
    paired_ci, treatment_ci, control_ci = mean_interval(paired), mean_interval(treatment_spread), mean_interval(control_spread)
    log_raw = [math.log(arm["search_to_macondo_wall_ratio"]) for arm in treatment]
    log_adjusted = [math.log(arm["search_to_adjusted_wall_ratio"]) for arm in treatment]
    log_cpu = [math.log(arm["cpu_ratio"]) for arm in treatment]
    raw_upper, adjusted_upper = mean_interval(log_raw, two_sided=False), mean_interval(log_adjusted, two_sided=False)
    result = {
        "experiment_id": "M-779", "status": "AGGREGATED_ONCE", "planned_clusters": len(SEEDS),
        "valid_clusters": len(valid), "invalid_or_unavailable_clusters": len(SEEDS) - len(valid),
        "collection_stop_events": [row for row in progress if row.get("event")],
        "paired_objective_transfer": {"treatment_minus_control_mean_spread_t95": paired_ci,
            "criterion_pass": bool(paired_ci and paired_ci["mean"] >= 8.0 and paired_ci["lower"] is not None and paired_ci["lower"] > 0),
            "criterion_reject": bool(paired_ci and paired_ci["upper"] is not None and paired_ci["upper"] < 0)},
        "absolute_strength": {"control_spread_t95": control_ci, "treatment_spread_t95": treatment_ci,
            "treatment_wins_draws_losses": {"wins": sum(a["wins"] for a in treatment), "draws": sum(a["draws"] for a in treatment), "losses": sum(a["losses"] for a in treatment)},
            "criterion_pass": bool(treatment_ci and treatment_ci["mean"] >= 10.0 and treatment_ci["lower"] is not None and treatment_ci["lower"] > 0)},
        "treatment_efficiency": {"raw_decision_wall_geometric_ratio": math.exp(statistics.mean(log_raw)),
            "raw_log_ratio_one_sided_95": raw_upper, "raw_criterion_pass": bool(raw_upper and raw_upper["upper"] < 0),
            "adjusted_decision_wall_geometric_ratio": math.exp(statistics.mean(log_adjusted)),
            "adjusted_log_ratio_one_sided_95": adjusted_upper, "adjusted_criterion_pass": bool(adjusted_upper and adjusted_upper["upper"] < 0),
            "process_cpu_geometric_ratio": math.exp(statistics.mean(log_cpu)), "process_cpu_log_ratio_t95": mean_interval(log_cpu)},
        "joint_strength_and_time_claim_pass": bool(treatment_ci and treatment_ci["mean"] >= 10.0 and treatment_ci["lower"] is not None and treatment_ci["lower"] > 0 and raw_upper and raw_upper["upper"] < 0 and adjusted_upper and adjusted_upper["upper"] < 0),
        "cluster_rows": rows, "source_hashes": {"aggregator_sha256": sha256(Path(__file__)), "source_freeze_sha256": sha256(EXP / "M-779_source_freeze_02.json")},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-779", "valid_clusters": len(valid),
                      "paired_delta": paired_ci, "treatment_strength": treatment_ci,
                      "joint_claim_pass": result["joint_strength_and_time_claim_pass"], "out": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
