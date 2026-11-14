"""M-401 isolated root worker; persists numeric regret/timing only."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts import m401_variable_pool_method as method


def _seed(label: str, row: dict) -> int:
    raw = f"M401:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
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
    try:
        analysis = method._analyze_root(row, lexicon)
    except method.InsufficientCandidatePool as exc:
        events_path.write_text("", encoding="utf-8")
        result = {
            "eligible": False,
            "seed": int(row["seed"]),
            "game_index": int(row["game_index"]),
            "turn_index": int(row["turn_index"]),
            "candidate_universe_count": exc.count,
            "calls_completed": 0,
        }
        result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        return result
    calls = 96 + 96 + analysis["holdout_calls"]
    if len(durations) != calls:
        raise ValueError(f"M-401 call count {len(durations)} != {calls}")
    if (analysis["narrow_evaluations"] != 96 or analysis["protected_evaluations"] != 96
            or analysis["holdout_worlds"] != 64
            or analysis["holdout_calls"] != method.holdout_call_count(analysis["candidate_universe_count"])):
        raise ValueError("M-401 frozen call accounting mismatch")
    if analysis.get("calls_completed") != len(durations):
        raise ValueError("M-401 method/worker call accounting mismatch")
    result = {
        **analysis,
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "discovery_calls_each_arm": 96,
        "holdout_calls": analysis["holdout_calls"],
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
