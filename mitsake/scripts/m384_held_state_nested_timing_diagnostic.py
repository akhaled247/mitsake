"""Measure M-384 explicit nested search costs on held public Scrabble states."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.tiles import DISTRIBUTION, Tile

ARMS = (
    ("uniform_fixed12", 8),
    ("paired_sequential_halving", 8),
    ("paired_sequential_halving", 12),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reconstruct(row: dict, lexicon) -> PublicView:
    board = Board()
    unseen = Counter(DISTRIBUTION)
    for r, raw in enumerate(row["board_before"]):
        for c, token in enumerate(raw):
            if token == ".":
                continue
            blank = token.islower()
            letter = token.upper()
            tile = Tile(letter, is_blank=True) if blank else Tile(letter)
            board.place(r, c, tile)
            unseen["?"] -= int(blank)
            unseen[letter] -= int(not blank)
    rack = tuple(
        Tile("?", is_blank=True) if token == "?" else Tile(token.upper())
        for token in row["acting_rack_before"]
    )
    for tile in rack:
        unseen["?" if tile.is_blank else tile.letter] -= 1
    if any(value < 0 for value in unseen.values()):
        raise ValueError(f"public tile accounting underflow at seed={row['seed']} turn={row['turn_index']}")
    player = int(row["player"])
    opponent_rack_size = int(row["rack_sizes_before"][1 - player])
    if sum(unseen.values()) != int(row["bag_count_before"]) + opponent_rack_size:
        raise ValueError(f"unseen count mismatch at seed={row['seed']} turn={row['turn_index']}")
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=opponent_rack_size,
        bag_count=int(row["bag_count_before"]),
        scores=tuple(int(value) for value in row["scores_before"]),
        player=player,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def select_states(trace_path: Path, lexicon) -> list[dict]:
    chosen: list[dict] = []
    per_seed: Counter[int] = Counter()
    seen: set[tuple] = set()
    with trace_path.open(encoding="utf-8") as stream:
        rows = sorted(
            (json.loads(line) for line in stream if line.strip()),
            key=lambda item: (int(item["seed"]), int(item["turn_index"])),
        )
    for row in rows:
        bag_count = int(row.get("bag_count_before", 0))
        if row.get("agent_id") != "search" or not 1 <= bag_count <= 20:
            continue
        if len(row.get("acting_rack_before", "")) != 7:
            continue
        seed = int(row["seed"])
        if per_seed[seed] >= 1:
            continue
        key = (
            tuple(row["board_before"]), row["acting_rack_before"], row["bag_count_before"],
            tuple(row["scores_before"]), row["player"], row["search_seat"],
        )
        if key in seen:
            continue
        reconstruct(row, lexicon)
        chosen.append(row)
        seen.add(key)
        per_seed[seed] += 1
        if len(chosen) == 10:
            break
    return chosen


def run_one(row: dict, lexicon, allocator: str, trials: int, seed: int) -> dict:
    view = reconstruct(row, lexicon)
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=trials,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
        search_depth2_allocator=allocator,
    )
    agent.choose(view)
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("search returned without SearchStats")
    timers = {
        "root_movegen_ms": float(stats.root_movegen_ms),
        "native_search_call_ms": float(stats.native_search_call_ms),
        "full_decision_wall_ms": float(stats.full_decision_wall_ms),
    }
    if not all(math.isfinite(value) and value >= 0.0 for value in timers.values()):
        raise ValueError("non-finite or negative M-383 timer")
    if len(stats.depth2_candidate_root_ids) != 12:
        raise ValueError("M-384 requires exactly 12 stable legal root IDs")
    if timers["root_movegen_ms"] > timers["native_search_call_ms"] + 2.0:
        raise ValueError("root movegen exceeds native call by more than 2 ms")
    if timers["native_search_call_ms"] > timers["full_decision_wall_ms"] + 2.0:
        raise ValueError("native call exceeds full decision by more than 2 ms")
    return {
        "root_ids": list(stats.depth2_candidate_root_ids),
        **timers,
        "native_post_root_ms": max(0.0, timers["native_search_call_ms"] - timers["root_movegen_ms"]),
        "python_and_outer_ms": max(0.0, timers["full_decision_wall_ms"] - timers["native_search_call_ms"]),
        "requested_calls": 12 * trials,
        "completed_calls": int(stats.depth2_trials_full),
        "fallback_calls": int(stats.depth2_trials_fallback_depth1),
        "cap_hit": bool(stats.depth2_cap_hit),
    }


def bootstrap_median(values: list[float], seed: int) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    samples = sorted(statistics.median(rng.choices(values, k=len(values))) for _ in range(10_000))
    return [samples[249], samples[9749]]


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if not audit.get("integrity_pass") or audit.get("experiment_id") != "M-377-observation":
        raise ValueError("M-310 M-377 observation audit failed or mismatched")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace_path, lexicon)
    if not states:
        raise ValueError("no eligible states in frozen M-384 filter")

    rows: list[dict] = []
    # One excluded warm-up per arm, all on the first selected state.
    for arm_index, (allocator, trials) in enumerate(ARMS):
        run_one(states[0], lexicon, allocator, trials, 384000 + arm_index)

    for state_index, state in enumerate(states):
        for repetition in range(3):
            seed = 384100 + state_index * 10 + repetition
            shift = (state_index + repetition) % len(ARMS)
            ordered_arms = ARMS[shift:] + ARMS[:shift]
            measurements = {}
            for allocator, trials in ordered_arms:
                measurements[f"{allocator}:{trials}"] = run_one(
                    state, lexicon, allocator, trials, seed
                )
            identities = [tuple(value["root_ids"]) for value in measurements.values()]
            root_ids_equal = bool(identities) and all(item == identities[0] for item in identities)
            rows.append({
                "state_index": state_index,
                "seed": int(state["seed"]),
                "turn_index": int(state["turn_index"]),
                "repetition": repetition,
                "same_root_ids_across_arms": root_ids_equal,
                "measurements": measurements,
            })

    by_state: dict[int, dict] = {}
    for state_index in range(len(states)):
        subset = [row for row in rows if row["state_index"] == state_index]
        complete = all(row["same_root_ids_across_arms"] for row in subset) and all(
            not item["cap_hit"] and item["completed_calls"] == item["requested_calls"]
            for row in subset for item in row["measurements"].values()
        )
        medians = {}
        for label in ("uniform_fixed12:8", "paired_sequential_halving:8", "paired_sequential_halving:12"):
            medians[label] = {
                field: statistics.median(item["measurements"][label][field] for item in subset)
                for field in (
                    "root_movegen_ms", "native_post_root_ms", "native_search_call_ms",
                    "full_decision_wall_ms", "python_and_outer_ms",
                )
            }
        base = medians["uniform_fixed12:8"]
        state_result = {
            "source_seed": int(states[state_index]["seed"]),
            "turn_index": int(states[state_index]["turn_index"]),
            "all_arms_complete": complete,
            "arm_medians": medians,
        }
        for trials, label in ((8, "paired_sequential_halving:8"), (12, "paired_sequential_halving:12")):
            for field in (
                "root_movegen_ms", "native_post_root_ms", "native_search_call_ms",
                "full_decision_wall_ms",
            ):
                state_result[f"paired{trials}_{field}_ratio"] = (
                    medians[label][field] / base[field]
                    if complete and base[field] > 0.0 else None
                )
        by_state[state_index] = state_result

    ratios = {
        field: [row[field] for row in by_state.values() if row[field] is not None]
        for trials in (8, 12)
        for field in (
            f"paired{trials}_root_movegen_ms_ratio",
            f"paired{trials}_native_post_root_ms_ratio",
            f"paired{trials}_native_search_call_ms_ratio",
            f"paired{trials}_full_decision_wall_ms_ratio",
        )
    }
    ratio_summary = {
        field: {
            "median": statistics.median(values) if values else None,
            "bootstrap_95": bootstrap_median(values, 3840001),
            "states": len(values),
        }
        for field, values in ratios.items()
    }
    root_parity = all(row["same_root_ids_across_arms"] for row in rows)
    any_incomplete = any(
        measurement["cap_hit"] or measurement["completed_calls"] != measurement["requested_calls"]
        for row in rows for measurement in row["measurements"].values()
    )
    result = {
        "schema_version": 1,
        "experiment_id": "M-384",
        "status": (
            "INVALID_ROOT_PARITY" if not root_parity else
            "PARTIAL_CAPS_OR_INCOMPLETE_CALLS" if any_incomplete else
            "DIAGNOSTIC_COMPLETE_NO_STRENGTH_INFERENCE"
        ),
        "source_trace_sha256": sha256(trace_path),
        "source_audit_sha256": sha256(audit_path),
        "states_selected": len(states),
        "states": by_state,
        "timed_repetitions_per_state_arm": 3,
        "warmups_excluded": len(ARMS),
        "same_root_ids_passed_all_runs": root_parity,
        "any_cap_or_incomplete_call": any_incomplete,
        "state_level_ratio_summary": ratio_summary,
        "run_records": rows,
        "interpretation": "timing mechanism only; no moves, values, or game outcomes analyzed",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.trace, args.audit, args.output), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
