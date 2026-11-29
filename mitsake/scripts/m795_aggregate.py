"""One-shot, frozen aggregation for the M795 adaptive-depth development screen."""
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
SEEDS = tuple(range(20297469, 20297477))
ARMS = ("control", "adaptive")
TRIALS = {"control": 16, "adaptive": 16}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def mean_interval(values: list[float], two_sided: bool = True) -> dict | None:
    if not values:
        return None
    mean = statistics.mean(values)
    n = len(values)
    if n < 2:
        return {"n": n, "mean": mean, "lower": None, "upper": None}
    se = statistics.stdev(values) / math.sqrt(n)
    quantile = (1 + 0.95) / 2 if two_sided else 0.95
    critical = float(student_t.ppf(quantile, n - 1))
    return {"n": n, "mean": mean, "lower": mean - critical * se, "upper": mean + critical * se}


def validate_arm(seed: int, arm: str) -> dict:
    folder = EXP / "M-795_data" / str(seed) / arm
    errors: list[str] = []
    process_path, panel_path = folder / "process_record.json", folder / "panel.json"
    turns_path, trace_path = folder / "turns.jsonl", folder / "direct_helper_processes.jsonl"
    if not all(path.is_file() for path in (process_path, panel_path, turns_path, trace_path)):
        return {"valid": False, "errors": ["missing_arm_artifact"], "seed": seed, "arm": arm}

    process = json.loads(process_path.read_text(encoding="utf-8"))
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    turns, traces = read_jsonl(turns_path), read_jsonl(trace_path)
    if process.get("integrity_status") != "INTEGRITY_PASS":
        errors.append("arm_integrity_not_pass")
    expected_config = {
        "lexicon": "nwl23", "opponent_bot": "macondo-simming", "candidates": 12,
        "trials": TRIALS[arm], "search_rollout_depth": 2,
        "search_rollout_depth_ms_cap": 6000, "search_candidate_pool": "equity_score_union",
        "search_parallel_rollouts": True, "search_adaptive_late_game_depth": arm == "adaptive", "search_adaptive_late_game_depth_plies": 6 if arm == "adaptive" else 4, "search_parallel_root_policy": "legacy_fixed",
        "search_depth2_allocator": "uniform", "search_depth2_objective": "spread",
        "search_exact_endgame_tile_threshold": 6,
    }
    if panel.get("experiment_id") != f"M-795-{arm}" or panel.get("seed") != seed:
        errors.append("panel_identity_mismatch")
    if panel.get("games") != 2 or panel.get("scheduled_games") != 2 or panel.get("truncated_games") != 0:
        errors.append("panel_game_count_mismatch")
    if not panel.get("seat_swap_pairs") or not panel.get("preserve_agent_racks"):
        errors.append("seat_swap_or_rack_preservation_missing")
    if any(panel.get(key) != value for key, value in expected_config.items()):
        errors.append("frozen_panel_configuration_mismatch")

    expected_calls = sum(row.get("agent_id") == "macondo-simming" for row in turns)
    trace_ids = [(row.get("pid"), row.get("create_filetime_100ns")) for row in traces]
    trace_ok = (
        expected_calls > 0 and len(traces) == expected_calls
        and len(set(trace_ids)) == len(trace_ids)
        and all(pid and created for pid, created in trace_ids)
        and all(row.get("returncode") == 0 and row.get("timed_out") is False
                and row.get("cpu_limit_fired") is False
                and row.get("exit_filetime_100ns", 0) >= row.get("create_filetime_100ns", 1)
                and row.get("kernel_cpu_seconds", -1) >= 0
                and row.get("user_cpu_seconds", -1) >= 0 for row in traces)
    )
    if not trace_ok or process.get("expected_helper_calls") != expected_calls:
        errors.append("direct_helper_coverage_invalid")
    macondo_turns = [row for row in turns if row.get("agent_id") == "macondo-simming"]
    if len(macondo_turns) != len(traces):
        errors.append("helper_wall_call_mapping_invalid")
    else:
        for turn, trace in zip(macondo_turns, traces):
            if float(turn.get("decision_elapsed_ms") or 0) <= 0 or float(trace.get("wall_seconds") or 0) <= 0:
                errors.append("nonpositive_helper_wall_measurement")
                break
    runtime = process.get("runtime", {})
    if runtime.get("mitsake_workers_requested") != 16 or runtime.get("macondo_sim_threads") != 16:
        errors.append("worker_configuration_mismatch")
    if {row.get("game_index") for row in turns} != {0, 1} or any(row.get("seed") != seed for row in turns):
        errors.append("turn_trace_seed_or_game_indices_invalid")
    games = panel.get("games_detail", [])
    if len(games) != 2 or sorted(row.get("index") for row in games) != [0, 1]:
        errors.append("game_detail_rows_invalid")
        games = []

    game_rows = []
    for game in games:
        index = game["index"]
        own_turns = [row for row in turns if row.get("game_index") == index and row.get("agent_id") == "search"]
        opp_turns = [row for row in turns if row.get("game_index") == index and row.get("agent_id") == "macondo-simming"]
        own_wall = sum(float(row.get("decision_elapsed_ms") or 0) for row in own_turns)
        opp_wall = sum(float(row.get("decision_elapsed_ms") or 0) for row in opp_turns)
        if game.get("spread_search") is None or game.get("outcome_a") not in (0.0, 0.5, 1.0):
            errors.append(f"game_{index}_outcome_missing")
        if own_wall <= 0 or opp_wall <= 0 or game.get("wall_seconds", 0) <= 0:
            errors.append(f"game_{index}_timing_missing")
        game_rows.append({
            "index": index, "spread": game.get("spread_search"), "outcome": game.get("outcome_a"),
            "mitsake_decision_wall_ms": own_wall, "macondo_decision_wall_ms": opp_wall,
            "game_wall_seconds": game.get("wall_seconds"),
            "depth2_cap_hits": game.get("depth2_cap_hits"),
            "depth2_trials_full": game.get("depth2_trials_full"),
            "depth2_trials_fallback_depth1": game.get("depth2_trials_fallback_depth1"),
            "search_decisions": game.get("search_decisions"),
        })
    if not process.get("collector_cpu_measurement_valid") or process.get("collector_cpu_seconds", 0) <= 0:
        errors.append("mitsake_process_cpu_invalid")

    helper_cpu = sum(float(row.get("kernel_cpu_seconds", 0)) + float(row.get("user_cpu_seconds", 0)) for row in traces)
    mitsake_cpu = float(process.get("collector_cpu_seconds") or 0)
    own_wall = sum(float(row["mitsake_decision_wall_ms"]) for row in game_rows)
    opp_wall = sum(float(row["macondo_decision_wall_ms"]) for row in game_rows)
    if helper_cpu <= 0 or own_wall <= 0 or opp_wall <= 0:
        errors.append("nonpositive_resource_measurement")
    return {
        "seed": seed, "arm": arm, "valid": not errors, "errors": errors, "games": game_rows,
        "mean_spread": statistics.mean([float(game["spread"]) for game in game_rows]) if len(game_rows) == 2 and all(game["spread"] is not None for game in game_rows) else None,
        "wins": sum(game["outcome"] == 1.0 for game in game_rows),
        "draws": sum(game["outcome"] == 0.5 for game in game_rows),
        "losses": sum(game["outcome"] == 0.0 for game in game_rows),
        "mitsake_decision_wall_ms": own_wall, "macondo_decision_wall_ms": opp_wall,
        "wall_ratio": own_wall / opp_wall if opp_wall > 0 else None,
        "game_wall_seconds": sum(float(game["game_wall_seconds"] or 0) for game in game_rows),
        "mitsake_process_cpu_seconds": mitsake_cpu, "macondo_helper_cpu_seconds": helper_cpu,
        "cpu_ratio": mitsake_cpu / helper_cpu if helper_cpu > 0 else None,
        "depth2_cap_hits": sum(int(game.get("depth2_cap_hits") or 0) for game in game_rows),
        "depth2_trials_full": sum(int(game.get("depth2_trials_full") or 0) for game in game_rows),
        "depth2_trials_fallback_depth1": sum(int(game.get("depth2_trials_fallback_depth1") or 0) for game in game_rows),
        "rollout_depth_counts": (panel.get("search_diagnostics") or {}).get("rollout_depth_counts", {}),
        "process_record_sha256": sha256(process_path), "panel_sha256": sha256(panel_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=EXP / "M-795_aggregate.json")
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing second aggregate or overwrite: {args.out}")
    freeze_path = EXP / "M-795_source_freeze.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    for relative, expected in freeze["source_hashes"].items():
        if sha256(REPO / relative) != expected:
            raise SystemExit(f"source changed since M795 freeze: {relative}")
    progress_path = EXP / "M-795_collection_progress.jsonl"
    progress = read_jsonl(progress_path) if progress_path.exists() else []
    if not any(row.get("event") in ("ALL_CLUSTERS_COMPLETED", "STOP_TOTAL_WALL_BOUND", "STOP_FIRST_INTEGRITY_FAILURE") for row in progress):
        raise SystemExit("collection stop/completion record missing; refusing outcome analysis")
    rows = []
    for seed in SEEDS:
        record_path = EXP / "M-795_data" / str(seed) / "process_record.json"
        if not record_path.is_file():
            rows.append({"seed": seed, "valid": False, "errors": ["missing_cluster_record"]})
            continue
        record = json.loads(record_path.read_text(encoding="utf-8"))
        if record.get("experiment_id") != "M-795" or record.get("status") != "INTEGRITY_PASS":
            rows.append({"seed": seed, "valid": False, "errors": ["cluster_integrity_not_pass"]})
            continue
        arms = {arm: validate_arm(seed, arm) for arm in ARMS}
        errors = [f"{arm}:{err}" for arm, result in arms.items() for err in result["errors"]]
        fingerprints = {}
        for arm in ARMS:
            turns = read_jsonl(EXP / "M-795_data" / str(seed) / arm / "turns.jsonl")
            fingerprints[arm] = {}
            for index in (0, 1):
                fingerprints[arm][index] = {}
                for key in ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint", "initial_remaining_bag_fingerprint"):
                    values = {row.get(key) for row in turns if row.get("game_index") == index and row.get(key)}
                    fingerprints[arm][index][key] = next(iter(values)) if len(values) == 1 else None
        for arm in ARMS[1:]:
            if fingerprints[arm] != fingerprints[ARMS[0]]:
                errors.append(f"initial_state_pairing_mismatch:{arm}")
        deltas = {arm: arms[arm]["mean_spread"] - arms["control"]["mean_spread"]
                  for arm in ("adaptive",)
                  if arms[arm]["mean_spread"] is not None and arms["control"]["mean_spread"] is not None}
        rows.append({"seed": seed, "valid": not errors, "errors": errors,
                     "paired_spread_delta_vs_control": deltas, "arms": arms,
                     "cluster_record_sha256": sha256(record_path)})

    valid = [row for row in rows if row["valid"]]
    if len(valid) < 7:
        raise SystemExit(f"registered minimum is 7 valid clusters; found {len(valid)}; no aggregate written")
    arms_summary = {}
    for arm in ARMS:
        values = [row["arms"][arm] for row in valid]
        spreads = [result["mean_spread"] for result in values]
        log_wall = [math.log(result["wall_ratio"]) for result in values]
        log_cpu = [math.log(result["cpu_ratio"]) for result in values]
        wall_upper = mean_interval(log_wall, two_sided=False)
        arms_summary[arm] = {
            "absolute_spread_t95": mean_interval(spreads),
            "wins_draws_losses": {name: sum(result[name] for result in values) for name in ("wins", "draws", "losses")},
            "decision_wall_geometric_ratio": math.exp(statistics.mean(log_wall)),
            "decision_wall_log_ratio_one_sided_95": wall_upper,
            "decision_wall_gate_pass": bool(wall_upper and wall_upper["upper"] < 0),
            "game_wall_seconds_mean_per_cluster": statistics.mean(result["game_wall_seconds"] for result in values),
            "mitsake_process_cpu_seconds_mean_per_cluster": statistics.mean(result["mitsake_process_cpu_seconds"] for result in values),
            "macondo_helper_cpu_seconds_mean_per_cluster": statistics.mean(result["macondo_helper_cpu_seconds"] for result in values),
            "process_cpu_geometric_ratio": math.exp(statistics.mean(log_cpu)),
            "depth2_cap_hits": sum(result["depth2_cap_hits"] for result in values),
            "depth2_trials_full": sum(result["depth2_trials_full"] for result in values),
            "depth2_trials_fallback_depth1": sum(result["depth2_trials_fallback_depth1"] for result in values),
            "rollout_depth_counts": {
                str(depth): sum(int(result["rollout_depth_counts"].get(str(depth), 0)) for result in values)
                for depth in (1, 2, 4, 6)
            },
        }
    comparisons = {}
    for arm in ("adaptive",):
        deltas = [row["paired_spread_delta_vs_control"][arm] for row in valid]
        paired_ci = mean_interval(deltas)
        abs_ci = arms_summary[arm]["absolute_spread_t95"]
        time_pass = arms_summary[arm]["decision_wall_gate_pass"]
        strength_pass = bool(paired_ci and paired_ci["mean"] >= 8 and paired_ci["lower"] is not None and paired_ci["lower"] > 0)
        absolute_pass = bool(abs_ci and abs_ci["mean"] >= 10 and abs_ci["lower"] is not None and abs_ci["lower"] > 0)
        comparisons[arm] = {
            "paired_delta_vs_control_t95": paired_ci,
            "paired_strength_gate_pass": strength_pass,
            "absolute_strength_gate_pass": absolute_pass,
            "decision_wall_gate_pass": time_pass,
            "development_confirmation_eligible": strength_pass and absolute_pass and time_pass,
        }
    result = {
        "experiment_id": "M-795", "status": "AGGREGATED_ONCE",
        "planned_clusters": len(SEEDS), "valid_clusters": len(valid),
        "invalid_or_unavailable_clusters": len(SEEDS) - len(valid),
        "collection_stop_events": [row for row in progress if row.get("event")],
        "arms": arms_summary, "comparisons": comparisons,
        "selected_arm": next((arm for arm in ("adaptive",) if comparisons[arm]["development_confirmation_eligible"]), None),
        "selection_rule": "adaptive late-depth arm only if all frozen development gates pass",
        "cluster_rows": rows,
        "source_hashes": {"aggregator_sha256": sha256(Path(__file__)), "source_freeze_sha256": sha256(freeze_path)},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-795", "valid_clusters": len(valid),
                      "comparisons": comparisons, "selected_arm": result["selected_arm"],
                      "out": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
