"""Compare serial and batched EX-279 posterior updates on frozen M315 states."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.opponent_belief import update_rack_posterior
from scripts.m312_posterior_phase_audit import _prior_move, _view
from scripts.m310_candidate_audit import _with_zero_streaks


def _seed(seed: int, game_index: int, turn: int) -> int:
    raw = f"EX279:{seed}:{game_index}:{turn}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _nearest_rank(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, int(fraction * len(ordered))))]


def _same_posterior(left, right) -> tuple[bool, float, int]:
    if (
        left.updated != right.updated
        or left.fallback_reason != right.fallback_reason
        or left.particle_count != right.particle_count
        or left.valid_particle_count != right.valid_particle_count
        or len(left.particles) != len(right.particles)
    ):
        return False, float("inf"), -1
    lmap = dict(left.particles)
    rmap = dict(right.particles)
    if lmap.keys() != rmap.keys():
        return False, float("inf"), -1
    errors = [abs(lmap[key] - rmap[key]) for key in lmap]
    max_error = max(errors, default=0.0)
    ess_error = abs(left.effective_sample_size - right.effective_sample_size)
    return max_error <= 1e-12 and ess_error <= 1e-12, max(max_error, ess_error), len(lmap)


def audit(trace_path: Path, output_path: Path, lexicon_path: str) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            games[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    selected = []
    for (seed, game_index), raw_rows in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda item: int(item["turn_index"])))
        for index, row in enumerate(rows):
            if (
                row.get("agent_id") == "macondo-simming"
                and row.get("move_kind") == "play"
                and index > 0
                and rows[index - 1].get("agent_id") == "search"
                and index + 1 < len(rows)
                and rows[index + 1].get("agent_id") == "search"
            ):
                selected.append((seed, game_index, row, rows[index - 1], rows[index + 1]))
                break

    results = []
    errors = []
    for position_index, (seed, game_index, reply, previous_row, current_row) in enumerate(selected):
        try:
            previous_view = _view(previous_row, lexicon)
            current_view = _view(current_row, lexicon)
            previous_move = _prior_move(previous_row, previous_view, lexicon)
            rng_seed = _seed(seed, game_index, int(reply["turn_index"]))
            args = (previous_view, previous_move, current_view)
            kwargs = {"particle_budget": 64, "temperature": 3.0, "normalized_softmax": True}

            def run(batched: bool):
                started = time.perf_counter()
                value = update_rack_posterior(
                    *args,
                    rng=random.Random(rng_seed),
                    batch_normalized_softmax=batched,
                    **kwargs,
                )
                return value, (time.perf_counter() - started) * 1000.0

            if position_index % 2 == 0:
                old, old_ms = run(False)
                new, new_ms = run(True)
            else:
                new, new_ms = run(True)
                old, old_ms = run(False)
            same, max_weight_error, unique_racks = _same_posterior(old, new)
            results.append({
                "seed": seed,
                "game_index": game_index,
                "reply_turn_index": int(reply["turn_index"]),
                "order": "serial_then_batch" if position_index % 2 == 0 else "batch_then_serial",
                "serial_wall_ms": old_ms,
                "batched_wall_ms": new_ms,
                "speedup_fraction": (old_ms - new_ms) / old_ms if old_ms else None,
                "parity": same,
                "max_weight_error": max_weight_error,
                "unique_current_racks": unique_racks,
                "serial_ess": old.effective_sample_size,
                "batched_ess": new.effective_sample_size,
                "fallback_reason": new.fallback_reason,
            })
        except Exception as exc:
            errors.append({"seed": seed, "game_index": game_index, "error": f"{type(exc).__name__}: {exc}"})

    serial_times = [row["serial_wall_ms"] for row in results]
    batch_times = [row["batched_wall_ms"] for row in results]
    speedups = [row["speedup_fraction"] for row in results if row["speedup_fraction"] is not None]
    parity_all = len(results) == 20 and all(row["parity"] for row in results) and not errors
    median_speedup = statistics.median(speedups) if speedups else None
    report = {
        "schema_version": 1,
        "experiment_id": "M-316",
        "purpose": "Frozen-state exact-output and posterior-update timing comparison; no strength claim",
        "trace_path": str(trace_path),
        "temperature": 3.0,
        "particle_budget": 64,
        "selected_positions": len(selected),
        "completed_pairs": len(results),
        "errors": errors,
        "parity_all_20": parity_all,
        "median_speedup_fraction": median_speedup,
        "speed_gate_passed": parity_all and median_speedup is not None and median_speedup >= 0.40,
        "serial_ms": {"median": statistics.median(serial_times) if serial_times else None,
                      "p90": _nearest_rank(serial_times, 0.9), "max": max(serial_times) if serial_times else None},
        "batched_ms": {"median": statistics.median(batch_times) if batch_times else None,
                       "p90": _nearest_rank(batch_times, 0.9), "max": max(batch_times) if batch_times else None},
        "updates": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    report = audit(args.turn_jsonl, args.output_json, args.lexicon)
    print(json.dumps({key: value for key, value in report.items() if key != "updates"}, indent=2))
    return 0 if report["speed_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
