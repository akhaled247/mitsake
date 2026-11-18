"""Frozen M666 paired-seed analysis for threshold-6 vs threshold-8 panels."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import mean, stdev

SEEDS = list(range(20296028, 20296048))


def load_panel(path: Path, threshold: int) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    expected = {
        "games": 40,
        "scheduled_games": 40,
        "truncated_games": 0,
        "opponent_bot": "macondo-simming",
        "search_exact_endgame_tile_threshold": threshold,
        "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 50.0,
        "search_cooperative_movegen_deadline": True,
        "search_candidate_pool": "equity4_score8_budget96",
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_depth2_rack_sampling": "uniform",
        "search_depth2_allocator": "uniform",
        "search_opponent_rack_model": "uniform",
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_rollout_depth": 2,
        "search_rollout_depth_ms_cap": 1200.0,
        "seat_swap_pairs": True,
        "preserve_agent_racks": False,
    }
    mismatches = {key: (data.get(key), value) for key, value in expected.items() if data.get(key) != value}
    if mismatches:
        raise ValueError(f"{path}: court mismatch {mismatches}")
    rows = data.get("games_detail")
    if not isinstance(rows, list) or len(rows) != 40:
        raise ValueError(f"{path}: expected 40 game rows")
    grouped: dict[int, list[dict]] = {}
    for row in rows:
        seed = row.get("seed")
        if seed not in SEEDS:
            raise ValueError(f"{path}: unexpected seed {seed}")
        if row.get("truncated") or row.get("end_reason") == "turn_limit":
            raise ValueError(f"{path}: truncated game seed={seed}")
        if row.get("decision_deadline_overrun_count", 0) != 0:
            raise ValueError(f"{path}: decision deadline overrun seed={seed}")
        if row.get("illegal_move_count", 0) != 0:
            raise ValueError(f"{path}: illegal move seed={seed}")
        grouped.setdefault(seed, []).append(row)
    if sorted(grouped) != SEEDS:
        raise ValueError(f"{path}: seed coverage mismatch")
    by_seed = {}
    for seed, pair in grouped.items():
        if any(row.get("pairing_key") != seed for row in pair):
            raise ValueError(f"{path}: pairing-key mismatch for seed={seed}")
        if len(pair) != 2 or pair[0].get("index", 0) % 2 == pair[1].get("index", 1) % 2:
            raise ValueError(f"{path}: malformed adjacent pair for seed={seed}")
        starts = [row.get("agent_a_starts") for row in pair]
        if set(starts) != {False, True}:
            raise ValueError(f"{path}: seat swap mismatch for seed={seed}: {starts}")
        by_seed[seed] = mean(float(row["spread_search"]) for row in pair)
    return {"summary": data, "by_seed": by_seed}


def analyze(control: dict, treatment: dict) -> dict:
    differences = [treatment["by_seed"][seed] - control["by_seed"][seed] for seed in SEEDS]
    avg = mean(differences)
    se = stdev(differences) / math.sqrt(len(differences))
    half = 2.093024054408263 * se  # t(0.975, 19), preregistered df=19.
    lower, upper = avg - half, avg + half
    return {
        "experiment_id": "M-666",
        "status": "ANALYZED_AFTER_BOTH_FROZEN_PANELS",
        "seed_groups": len(SEEDS),
        "games_per_arm": 40,
        "paired_seed_cluster_differences": {
            str(seed): differences[i] for i, seed in enumerate(SEEDS)
        },
        "paired_mean_spread_delta_treatment_minus_control": avg,
        "paired_t_95_ci_df19": [lower, upper],
        "control_mean_spread": control["summary"]["mean_spread"],
        "treatment_mean_spread": treatment["summary"]["mean_spread"],
        "control_wdl": [control["summary"]["wins"], control["summary"]["draws"], control["summary"]["losses"]],
        "treatment_wdl": [treatment["summary"]["wins"], treatment["summary"]["draws"], treatment["summary"]["losses"]],
        "advancement_gate": {
            "paired_mean_at_least_8": avg >= 8.0,
            "ci_lower_above_zero": lower > 0.0,
            "passed": avg >= 8.0 and lower > 0.0,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--treatment", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(f"refusing to overwrite {args.out}")
    result = analyze(load_panel(args.control, 6), load_panel(args.treatment, 8))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
