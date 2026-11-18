"""Paired deterministic parity/runtime fixture for the M697 native kernel."""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    native_softmax_action_probabilities_shared_superrack,
    native_softmax_action_probabilities_shared_superrack_multi_temperature,
)
from scrabble_engine.profile_rack_inference import enumerate_physical_racks
from scrabble_engine.tiles import Tile

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / (
    "M-697_multi_temperature_fixture_results.json"
)
TEMPERATURES = (4.0, 8.0)


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit("M697 multi-temperature fixture is write-once")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    rack = tuple(Tile(ch) for ch in "AEINRST")
    racks, _ = enumerate_physical_racks({ch: 1 for ch in "AEINRSTBC?"}, 7)
    move = generate_plays(board, rack, lexicon)[0]

    multi = native_softmax_action_probabilities_shared_superrack_multi_temperature(
        board, list(racks), move, lexicon, TEMPERATURES
    )
    singles = [
        native_softmax_action_probabilities_shared_superrack(
            board, list(racks), move, lexicon, temperature
        )
        for temperature in TEMPERATURES
    ]
    max_probability_delta = 0.0
    count_mismatches = 0
    for rack_index, (probabilities, multi_count) in enumerate(multi):
        for style_index, single_rows in enumerate(singles):
            single_probability, single_count = single_rows[rack_index]
            max_probability_delta = max(
                max_probability_delta, abs(probabilities[style_index] - single_probability)
            )
            count_mismatches += multi_count != single_count
    if max_probability_delta > 1e-12 or count_mismatches:
        raise AssertionError(("multi-temperature parity failure", max_probability_delta,
                              count_mismatches))

    multi_ms = []
    two_single_ms = []
    for _ in range(3):
        started = time.perf_counter()
        native_softmax_action_probabilities_shared_superrack_multi_temperature(
            board, list(racks), move, lexicon, TEMPERATURES
        )
        multi_ms.append((time.perf_counter() - started) * 1000.0)
        started = time.perf_counter()
        for temperature in TEMPERATURES:
            native_softmax_action_probabilities_shared_superrack(
                board, list(racks), move, lexicon, temperature
            )
        two_single_ms.append((time.perf_counter() - started) * 1000.0)

    result = {
        "experiment_id": "M-697",
        "stage": "deterministic_multi_temperature_kernel_fixture",
        "status": "EXACT_PARITY_RUNTIME_SIGNAL",
        "fixture": {
            "lexicon": "NWL23", "board": "empty opening board",
            "rack_source": "AEINRST", "unseen_pool": "AEINRSTBC?",
            "physical_rack_hypotheses": len(racks), "observed_move_placements": len(move.placements),
            "temperatures": list(TEMPERATURES),
        },
        "max_probability_delta": max_probability_delta,
        "legal_count_mismatches": count_mismatches,
        "multi_temperature_native_ms": multi_ms,
        "two_single_temperature_native_ms": two_single_ms,
        "median_latency_ratio": statistics.median(multi_ms)
        / statistics.median(two_single_ms),
        "interpretation": (
            "One deterministic synthetic fixture only; native exact parity and a "
            "runtime signal, not cohort feasibility or competitive-strength evidence."
        ),
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
