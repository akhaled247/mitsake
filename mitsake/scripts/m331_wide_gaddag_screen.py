"""Paired exact parity/timing screen for the isolated wide-pointer GADDAG."""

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
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.opponent_belief import update_rack_posterior
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m312_posterior_phase_audit import _prior_move, _view
from scripts.m315_ex279_timing_gate import _seed


def _nearest(values: list[float], fraction: float):
    values = sorted(values)
    return values[min(len(values) - 1, int(fraction * len(values)))] if values else None


def _selected(trace: Path):
    games = defaultdict(list)
    for line in trace.open(encoding="utf-8"):
        row = json.loads(line)
        games[(int(row["seed"]), int(row["game_index"]))].append(row)
    selected = []
    for (seed, game), raw in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw, key=lambda row: int(row["turn_index"])))
        for i, row in enumerate(rows):
            if (row.get("agent_id") == "macondo-simming" and row.get("move_kind") == "play"
                    and i > 0 and rows[i - 1].get("agent_id") == "search"
                    and i + 1 < len(rows) and rows[i + 1].get("agent_id") == "search"):
                selected.append((seed, game, row, rows[i - 1], rows[i + 1]))
                break
    return selected


def audit(trace: Path, output: Path, lexicon_path: str) -> dict:
    import scrabble_native

    lexicon = get_cached_lexicon(lexicon_path)
    selected = _selected(trace)
    started = time.perf_counter()
    node_count = scrabble_native.init_gaddag_from_words(sorted(lexicon.words))
    build_seconds = time.perf_counter() - started
    original = native_bridge.native_softmax_action_probabilities
    rows_out, errors = [], []

    try:
        for position, (seed, game, reply, previous_row, current_row) in enumerate(selected):
            previous = _view(previous_row, lexicon)
            current = _view(current_row, lexicon)
            move = _prior_move(previous_row, previous, lexicon)
            rng_seed = _seed(seed, game, int(reply["turn_index"]))

            def run(use_gaddag: bool):
                calls = []
                target = (native_bridge.native_gaddag_softmax_action_probabilities
                          if use_gaddag else native_bridge.native_softmax_action_probabilities_streaming)

                def measured(*args, **kwargs):
                    kwargs.pop("compact_dedup", None)
                    call_start = time.perf_counter()
                    values = target(*args, **kwargs)
                    calls.append({"elapsed_ms": (time.perf_counter() - call_start) * 1000,
                                  "values": values, "board": args[0], "racks": args[1]})
                    return values

                native_bridge.native_softmax_action_probabilities = measured
                try:
                    update_start = time.perf_counter()
                    posterior = update_rack_posterior(
                        previous, move, current, rng=random.Random(rng_seed),
                        particle_budget=64, temperature=3.0, normalized_softmax=True,
                        batch_normalized_softmax=True,
                    )
                    update_ms = (time.perf_counter() - update_start) * 1000
                finally:
                    native_bridge.native_softmax_action_probabilities = original
                return posterior, calls, update_ms

            try:
                control_first = position % 2 == 0
                if control_first:
                    control, control_calls, control_update = run(False)
                    treatment, treatment_calls, treatment_update = run(True)
                else:
                    treatment, treatment_calls, treatment_update = run(True)
                    control, control_calls, control_update = run(False)
                control_values = control_calls[0]["values"]
                treatment_values = treatment_calls[0]["values"]
                probability_error = max(
                    (abs(a[0] - b[0]) for a, b in zip(control_values, treatment_values, strict=True)),
                    default=0.0,
                )
                counts_equal = all(a[1] == b[1] for a, b in zip(control_values, treatment_values, strict=True))
                action_parity = all(native_bridge.native_compare_gaddag_plays(
                    treatment_calls[0]["board"], treatment_calls[0]["racks"], lexicon
                ))
                control_weights, treatment_weights = dict(control.particles), dict(treatment.particles)
                posterior_error = max(
                    (abs(control_weights[key] - treatment_weights[key]) for key in control_weights.keys() & treatment_weights.keys()),
                    default=0.0,
                )
                parity = (
                    len(control_values) == len(treatment_values) == 64
                    and counts_equal and action_parity and probability_error <= 1e-12
                    and control_weights.keys() == treatment_weights.keys()
                    and posterior_error <= 1e-12
                    and abs(control.effective_sample_size - treatment.effective_sample_size) <= 1e-12
                )
                rows_out.append({
                    "seed": seed, "game_index": game,
                    "reply_turn_index": int(reply["turn_index"]),
                    "order": "control_then_treatment" if control_first else "treatment_then_control",
                    "control_native_ms": control_calls[0]["elapsed_ms"],
                    "treatment_native_ms": treatment_calls[0]["elapsed_ms"],
                    "control_update_ms": control_update, "treatment_update_ms": treatment_update,
                    "max_probability_abs_error": probability_error,
                    "rack_world_count_parity": counts_equal, "complete_action_set_parity": action_parity,
                    "posterior_weight_max_error": posterior_error,
                    "parity": parity,
                })
            except Exception as exc:
                errors.append({"seed": seed, "game_index": game, "error": f"{type(exc).__name__}: {exc}"})
            finally:
                native_bridge.native_softmax_action_probabilities = original
    finally:
        native_bridge.native_softmax_action_probabilities = original

    control_times = [row["control_native_ms"] for row in rows_out]
    treatment_times = [row["treatment_native_ms"] for row in rows_out]
    speedups = [(a - b) / a for a, b in zip(control_times, treatment_times) if a > 0]
    exact = len(selected) == len(rows_out) == 20 and not errors and all(row["parity"] for row in rows_out)
    report = {
        "schema_version": 1, "experiment_id": "M-331",
        "trace_path": str(trace), "trace_sha256": hashlib.sha256(trace.read_bytes()).hexdigest(),
        "selected_positions": len(selected), "completed_pairs": len(rows_out), "errors": errors,
        "gaddag_nodes": node_count, "gaddag_build_seconds": build_seconds,
        "exact_parity_all_20": exact,
        "median_speedup_fraction": statistics.median(speedups) if speedups else None,
        "control_p50_ms": statistics.median(control_times) if control_times else None,
        "treatment_p50_ms": statistics.median(treatment_times) if treatment_times else None,
        "control_p90_ms": _nearest(control_times, .9),
        "treatment_p90_ms": _nearest(treatment_times, .9),
        "timing_gate_passed": exact and statistics.median(speedups) >= .20
            and _nearest(treatment_times, .9) <= _nearest(control_times, .9),
        "states": rows_out,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    result = audit(args.turn_jsonl, args.output_json, args.lexicon)
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))
    return 0 if result["timing_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
