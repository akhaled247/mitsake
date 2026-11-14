"""Measure M-382 search-stage costs on identical public Scrabble states."""

from __future__ import annotations

import argparse
import hashlib
import json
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
        if row.get("agent_id") != "search" or int(row.get("bag_count_before", 0)) < 21:
            continue
        if len(row.get("acting_rack_before", "")) != 7:
            continue
        seed = int(row["seed"])
        if per_seed[seed] >= 2:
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
    return {
        "root_ids": list(stats.depth2_candidate_root_ids),
        "root_gen_ms": float(stats.root_gen_seconds) * 1000.0,
        "rollout_ms": float(stats.rollout_elapsed_ms),
        "total_decision_ms": float(stats.wall_seconds) * 1000.0,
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
    if not audit.get("integrity_pass") or audit.get("experiment_id") != "M-381-screen-control":
        raise ValueError("M-310 control-trace audit failed or mismatched")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace_path, lexicon)
    if not states:
        raise ValueError("no eligible states in frozen M-382 filter")

    rows: list[dict] = []
    # One excluded warm-up per arm, all on the first selected state.
    for arm_index, (allocator, trials) in enumerate(ARMS):
        run_one(states[0], lexicon, allocator, trials, 382000 + arm_index)

    for state_index, state in enumerate(states):
        for repetition in range(3):
            seed = 382100 + state_index * 10 + repetition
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
        medians = {}
        for label in ("uniform_fixed12:8", "paired_sequential_halving:8", "paired_sequential_halving:12"):
            medians[label] = {
                field: statistics.median(item["measurements"][label][field] for item in subset)
                for field in ("root_gen_ms", "rollout_ms", "total_decision_ms")
            }
        base = medians["uniform_fixed12:8"]
        by_state[state_index] = {
            "source_seed": int(states[state_index]["seed"]),
            "turn_index": int(states[state_index]["turn_index"]),
            "arm_medians": medians,
            "paired96_root_gen_ratio": (
                medians["paired_sequential_halving:8"]["root_gen_ms"] / base["root_gen_ms"]
                if base["root_gen_ms"] else None
            ),
            "paired96_rollout_ratio": (
                medians["paired_sequential_halving:8"]["rollout_ms"] / base["rollout_ms"]
                if base["rollout_ms"] else None
            ),
            "paired144_rollout_ratio": (
                medians["paired_sequential_halving:12"]["rollout_ms"] / base["rollout_ms"]
                if base["rollout_ms"] else None
            ),
        }

    ratios = {
        field: [row[field] for row in by_state.values() if row[field] is not None]
        for field in ("paired96_root_gen_ratio", "paired96_rollout_ratio", "paired144_rollout_ratio")
    }
    result = {
        "schema_version": 1,
        "experiment_id": "M-382",
        "status": "DIAGNOSTIC_COMPLETE_NO_STRENGTH_INFERENCE",
        "source_trace_sha256": sha256(trace_path),
        "source_audit_sha256": sha256(audit_path),
        "states_selected": len(states),
        "states": by_state,
        "timed_repetitions_per_state_arm": 3,
        "warmups_excluded": len(ARMS),
        "same_root_ids_passed_all_runs": all(row["same_root_ids_across_arms"] for row in rows),
        "any_cap_or_incomplete_call": any(
            measurement["cap_hit"] or measurement["completed_calls"] != measurement["requested_calls"]
            for row in rows for measurement in row["measurements"].values()
        ),
        "state_level_paired96_root_gen_ratio_median": statistics.median(ratios["paired96_root_gen_ratio"]) if ratios["paired96_root_gen_ratio"] else None,
        "state_level_paired96_root_gen_ratio_bootstrap_95": bootstrap_median(ratios["paired96_root_gen_ratio"], 3820001),
        "state_level_paired96_rollout_ratio_median": statistics.median(ratios["paired96_rollout_ratio"]) if ratios["paired96_rollout_ratio"] else None,
        "state_level_paired96_rollout_ratio_bootstrap_95": bootstrap_median(ratios["paired96_rollout_ratio"], 3820001),
        "state_level_paired144_rollout_ratio_median": statistics.median(ratios["paired144_rollout_ratio"]) if ratios["paired144_rollout_ratio"] else None,
        "state_level_paired144_rollout_ratio_bootstrap_95": bootstrap_median(ratios["paired144_rollout_ratio"], 3820001),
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
