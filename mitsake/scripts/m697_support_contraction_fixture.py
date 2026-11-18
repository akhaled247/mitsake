"""Paired deterministic likelihood-runtime fixture for M697 support contraction."""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.profile_rack_inference import (
    contract_rack_support_for_move,
    enumerate_physical_racks,
    infer_rack_tile_probabilities,
    native_equity_softmax_likelihoods,
)
from scrabble_engine.tiles import Tile

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / (
    "M-697_support_contraction_fixture_results.json"
)
TEMPERATURES = (4.0, 8.0)


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit("M697 support-contraction fixture is write-once")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    actual_rack = tuple(Tile(ch) for ch in "AEINRST")
    racks, priors = enumerate_physical_racks(
        {ch: 1 for ch in "AEINRSTBC?"}, 7
    )
    move = generate_plays(board, actual_rack, lexicon)[0]
    contracted_racks, contracted_priors = contract_rack_support_for_move(
        racks, priors, move
    )
    full_tile, full_style, _, _ = infer_rack_tile_probabilities(
        racks, priors,
        native_equity_softmax_likelihoods(board, racks, move, lexicon, TEMPERATURES),
        (0.5, 0.5), 7,
    )
    contracted_tile, contracted_style, _, _ = infer_rack_tile_probabilities(
        contracted_racks, contracted_priors,
        native_equity_softmax_likelihoods(
            board, contracted_racks, move, lexicon, TEMPERATURES
        ),
        (0.5, 0.5), 7,
    )
    if (len(racks) != 120 or len(contracted_racks) != 1
            or max(abs(a - b) for a, b in zip(full_tile, contracted_tile)) > 1e-12
            or max(abs(a - b) for a, b in zip(full_style, contracted_style)) > 1e-12):
        raise AssertionError("M697 exact support contraction failed fixture parity")

    full_ms = []
    contracted_ms = []
    for _ in range(3):
        started = time.perf_counter()
        full_likelihoods = native_equity_softmax_likelihoods(
            board, racks, move, lexicon, TEMPERATURES
        )
        full_ms.append((time.perf_counter() - started) * 1000.0)
        started = time.perf_counter()
        contracted_likelihoods = native_equity_softmax_likelihoods(
            board, contracted_racks, move, lexicon, TEMPERATURES
        )
        contracted_ms.append((time.perf_counter() - started) * 1000.0)
        if any(full_likelihoods[racks.index(rack)] != row
               for rack, row in zip(contracted_racks, contracted_likelihoods)):
            raise AssertionError("M697 full/contracted native likelihoods differ")

    result = {
        "experiment_id": "M-697",
        "stage": "deterministic_support_contraction_fixture",
        "status": "EXACT_PARITY_RUNTIME_SIGNAL",
        "fixture": {
            "lexicon": "NWL23", "board": "empty opening board",
            "actual_rack": "AEINRST", "unseen_pool": "AEINRSTBC?",
            "physical_rack_hypotheses": len(racks),
            "retained_hypotheses": len(contracted_racks),
            "observed_move_placements": len(move.placements),
            "temperatures": list(TEMPERATURES),
        },
        "full_support_native_ms": full_ms,
        "contracted_support_native_ms": contracted_ms,
        "median_latency_ratio": statistics.median(contracted_ms)
        / statistics.median(full_ms),
        "posterior_max_abs_delta": max(
            max(abs(a - b) for a, b in zip(full_tile, contracted_tile)),
            max(abs(a - b) for a, b in zip(full_style, contracted_style)),
        ),
        "interpretation": (
            "One deterministic synthetic opening fixture only; exact parity and a "
            "runtime signal, not cohort feasibility or competitive-strength evidence."
        ),
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
