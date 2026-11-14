"""Isolated M-391 worker; emits timing/counts only, never move values."""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts import m390_protected_incumbent as method


def run(row_path: Path, result_path: Path, events_path: Path) -> dict:
    row = json.loads(row_path.read_text(encoding="utf-8"))
    started = time.perf_counter()
    durations: list[float] = []
    last_heartbeat = started
    scalar_value = method._value

    def timed_value(view, move, world, seed: int, deadline: float) -> float:
        nonlocal last_heartbeat
        call_started = time.perf_counter()
        value = scalar_value(view, move, world, seed, deadline)
        elapsed = time.perf_counter() - call_started
        durations.append(elapsed)
        if len(durations) % 64 == 0:
            now = time.perf_counter()
            record = {
                "calls_completed": len(durations),
                "call_elapsed_seconds": elapsed,
                "elapsed_seconds": now - started,
                "since_previous_heartbeat_seconds": now - last_heartbeat,
            }
            with events_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, separators=(",", ":")) + "\n")
                stream.flush()
            last_heartbeat = now
        return value

    method._value = timed_value
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    analysis = method._analyze_root(row, lexicon)
    expected_calls = 96 + 96 + 48 * 64
    if len(durations) != expected_calls:
        raise ValueError(f"M-391 observed {len(durations)} evaluator calls, expected {expected_calls}")
    if analysis["narrow"]["evaluations"] != 96 or analysis["protected"]["evaluations"] != 96:
        raise ValueError("M-391 discovery call accounting mismatch")
    if analysis["holdout_worlds"] != 64:
        raise ValueError("M-391 holdout count mismatch")
    result = {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "calls_completed": len(durations),
        "discovery_calls_each_arm": 96,
        "holdout_calls": 48 * 64,
        "holdout_worlds": 64,
        "elapsed_seconds": time.perf_counter() - started,
        "call_mean_seconds": statistics.fmean(durations),
        "call_median_seconds": statistics.median(durations),
        "call_p95_seconds": sorted(durations)[int(0.95 * (len(durations) - 1))],
        "call_max_seconds": max(durations),
    }
    result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--row", type=Path, required=True)
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--events", type=Path, required=True)
    args = parser.parse_args()
    run(args.row, args.result, args.events)


if __name__ == "__main__":
    main()
