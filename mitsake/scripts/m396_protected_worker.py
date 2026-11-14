"""M-396 isolated root worker; persists numeric regret/timing only."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts import m390_protected_incumbent as method


def _seed(label: str, row: dict) -> int:
    raw = f"M396:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def run(row_path: Path, result_path: Path, events_path: Path) -> dict:
    row = json.loads(row_path.read_text(encoding="utf-8"))
    method._seed = _seed
    scalar_value = method._value
    durations = []
    started = time.perf_counter()
    heartbeat = started

    def timed_value(view, move, world, seed: int, deadline: float) -> float:
        nonlocal heartbeat
        call_started = time.perf_counter()
        value = scalar_value(view, move, world, seed, deadline)
        elapsed = time.perf_counter() - call_started
        durations.append(elapsed)
        if len(durations) % 64 == 0:
            now = time.perf_counter()
            with events_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({
                    "calls_completed": len(durations),
                    "call_elapsed_seconds": elapsed,
                    "elapsed_seconds": now - started,
                    "since_previous_heartbeat_seconds": now - heartbeat,
                }, separators=(",", ":")) + "\n")
                stream.flush()
            heartbeat = now
        return value

    method._value = timed_value
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    analysis = method._analyze_root(row, lexicon)
    calls = 96 + 96 + 48 * 64
    if len(durations) != calls:
        raise ValueError(f"M-396 call count {len(durations)} != {calls}")
    if (analysis["narrow"]["evaluations"] != 96 or analysis["protected"]["evaluations"] != 96
            or analysis["holdout_worlds"] != 64):
        raise ValueError("M-396 frozen call accounting mismatch")
    result = {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "narrow_holdout_regret": analysis["narrow_holdout_regret"],
        "protected_holdout_regret": analysis["protected_holdout_regret"],
        "protected_selected_challenger": analysis["protected_selected_challenger"],
        "protected_displaced_core_incumbent": analysis["protected_displaced_core_incumbent"],
        "discovery_calls_each_arm": 96,
        "holdout_calls": 3072,
        "holdout_worlds": 64,
        "calls_completed": len(durations),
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
