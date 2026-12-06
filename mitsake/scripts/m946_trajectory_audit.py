#!/usr/bin/env python3
"""Exploratory audit of first paired-path divergence in the M946 screen.

This is descriptive only. In particular, opponent racks are not recorded in
the turn log, so an opponent action mismatch at an otherwise equal public
state cannot distinguish random hidden draws from opponent policy randomness.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path

from scipy import stats


PUBLIC_STATE = (
    "board_before",
    "scores_before",
    "bag_count_before",
    "rack_sizes_before",
)


def load_turns(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    counts: dict[str, int] = {}
    examples: list[dict] = []
    paired_search_decisions = 0
    matched_search_times: list[tuple[float, float]] = []
    matched_seed_time_log_ratios: list[float] = []
    for seed_dir in sorted((args.experiment / "data").iterdir()):
        if not seed_dir.is_dir():
            continue
        paths = [seed_dir / arm / "turns.jsonl" for arm in
                 ("pre_m936", "bagless_terminal_corrected")]
        if not all(p.exists() for p in paths):
            continue
        control, treatment = (load_turns(p) for p in paths)
        diverged = False
        seed_search_times = [0.0, 0.0]
        for index, (left, right) in enumerate(zip(control, treatment)):
            public_equal = all(left.get(k) == right.get(k) for k in PUBLIC_STATE)
            actor_equal = left.get("agent_id") == right.get("agent_id")
            rack_known = "acting_rack_before" in left and "acting_rack_before" in right
            rack_equal = not rack_known or left["acting_rack_before"] == right["acting_rack_before"]
            if public_equal and actor_equal and rack_equal and left.get("agent_id") == "search":
                paired_search_decisions += 1
                if left.get("decision_elapsed_ms", 0) > 0 and right.get("decision_elapsed_ms", 0) > 0:
                    matched_search_times.append((left["decision_elapsed_ms"], right["decision_elapsed_ms"]))
                    seed_search_times[0] += left["decision_elapsed_ms"]
                    seed_search_times[1] += right["decision_elapsed_ms"]
            if not (public_equal and actor_equal and rack_equal):
                key = "first_divergence_state_mismatch"
                counts[key] = counts.get(key, 0) + 1
                examples.append({"seed": seed_dir.name, "turn": index, "kind": key})
                diverged = True
                break
            if left.get("move_notation") != right.get("move_notation"):
                key = f"first_divergence_action:{left.get('agent_id')}"
                counts[key] = counts.get(key, 0) + 1
                examples.append({
                    "seed": seed_dir.name,
                    "turn": index,
                    "agent": left.get("agent_id"),
                    "control_move": left.get("move_notation"),
                    "treatment_move": right.get("move_notation"),
                    "public_state_equal": public_equal,
                    "acting_rack_equal": rack_equal if rack_known else None,
                })
                diverged = True
                break
        if not diverged:
            counts["same_path_through_shorter_game"] = counts.get("same_path_through_shorter_game", 0) + 1
        if seed_search_times[0] > 0 and seed_search_times[1] > 0:
            matched_seed_time_log_ratios.append(math.log(seed_search_times[1] / seed_search_times[0]))

    # Position inspected by hand: first Mitsake action divergence at an
    # identical full decision state after the bag emptied.
    position = {}
    for arm in ("pre_m936", "bagless_terminal_corrected"):
        turns_path = args.experiment / "data/20298075" / arm / "turns.jsonl"
        row = next(x for x in load_turns(turns_path) if x.get("turn_index") == 24)
        diag = row["search_decision_diagnostics"]
        candidate = next(c for c in diag["candidates"] if c["candidate_index"] == 3)
        position[arm] = {
            "move": row["move_notation"],
            "rack": row.get("acting_rack_before"),
            "bag_count": row["bag_count_before"],
            "scores_before": row["scores_before"],
            "candidate_count": diag["candidate_count"],
            "candidate_mean_utility": candidate["mean_utility"],
            "candidate_root_id": candidate["root_id"],
        }

    time_ratios = [treatment / control for control, treatment in matched_search_times]
    seed_log_ratios = matched_seed_time_log_ratios
    seed_log_mean = statistics.mean(seed_log_ratios)
    seed_log_se = stats.sem(seed_log_ratios)
    seed_log_q = stats.t.ppf(0.975, len(seed_log_ratios) - 1)
    seed_log_ci = (seed_log_mean - seed_log_q * seed_log_se, seed_log_mean + seed_log_q * seed_log_se)
    result = {
        "experiment": "M-946",
        "status": "exploratory_descriptive_only",
        "paired_seed_count": sum(counts.values()),
        "first_divergence_counts": counts,
        "matched_search_decisions_before_divergence": paired_search_decisions,
        "matched_search_decision_time_descriptive": {
            "n": len(matched_search_times),
            "control_mean_ms": statistics.mean(x for x, _ in matched_search_times),
            "treatment_mean_ms": statistics.mean(y for _, y in matched_search_times),
            "treatment_control_geometric_ratio": math.exp(statistics.mean(math.log(r) for r in time_ratios)),
            "paired_seed_prefix_geometric_ratio": math.exp(seed_log_mean),
            "paired_seed_prefix_ratio_95_ci": [math.exp(seed_log_ci[0]), math.exp(seed_log_ci[1])],
            "paired_seed_count": len(seed_log_ratios),
            "note": "Descriptive only; rows are clustered within games and this is not a registered efficiency endpoint.",
        },
        "bagless_terminal_position_seed_20298075_turn_24": position,
        "interpretation_limit": (
            "Opponent acting racks are absent from turn logs. An opponent move can differ at an equal public state because hidden draws differ; this audit does not identify the source."
        ),
        "examples": examples,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
