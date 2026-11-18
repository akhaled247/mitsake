"""M633 replay of the frozen M603 runtime protocol with separate output."""

from __future__ import annotations

import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_sample_softmax_reply, native_topk_static_equity
from scrabble_engine.tiles import Tile

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-603_reply_fixtures.json"
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-633_runtime_results.json"
WARMUPS = 5
REPETITIONS = 30


def decode_fixture(item: dict) -> tuple[Board, list[Tile]]:
    board = Board()
    for row, line in enumerate(item["board_rows"]):
        for col, char in enumerate(line):
            if char != ".":
                board.place(row, col, Tile(char.upper(), char.islower()))
    rack = [Tile("?", True) if token == "?" else Tile(token.upper(), token.islower()) for token in item["rack"]]
    return board, rack


def call(method: str, board: Board, rack: list[Tile], lexicon, seed: int) -> tuple[int, float]:
    started = time.perf_counter_ns()
    if method == "full_collector":
        plays = native_topk_static_equity(board, rack, lexicon, k=2 * sys.maxsize + 1)
        count = len(plays)
        if not plays:
            raise RuntimeError("fixture unexpectedly had no legal plays")
    else:
        temperature = {"stream_t4": 4.0, "stream_t6": 6.0}[method]
        play, count = native_sample_softmax_reply(
            board, rack, lexicon, temperature=temperature, seed=seed
        )
        if play is None:
            raise RuntimeError("fixture unexpectedly had no sampled play")
    return count, (time.perf_counter_ns() - started) / 1_000_000


def main() -> None:
    frozen_bytes = FIXTURES.read_bytes()
    frozen = json.loads(frozen_bytes)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for item in frozen["fixtures"]:
        board, rack = decode_fixture(item)
        counts = {}
        for method in ("full_collector", "stream_t4", "stream_t6"):
            for index in range(WARMUPS):
                count, _ = call(method, board, rack, lexicon, item["rack_seed"] + index)
                counts[method] = count
        if any(counts[method] != item["legal_moves"] for method in counts):
            raise RuntimeError(f"legal action count mismatch for {item['fixture_id']}: {counts}")
        samples = {method: [] for method in counts}
        for index in range(REPETITIONS):
            pair_order = ("full_collector", "stream_t4") if index % 2 == 0 else ("stream_t4", "full_collector")
            for method in pair_order:
                count, elapsed = call(method, board, rack, lexicon, item["rack_seed"] + 1000 + index)
                if count != counts[method]:
                    raise RuntimeError(f"unstable action count in {item['fixture_id']}")
                samples[method].append(elapsed)
            count, elapsed = call("stream_t6", board, rack, lexicon, item["rack_seed"] + 1000 + index)
            if count != counts["stream_t6"]:
                raise RuntimeError(f"unstable T6 support in {item['fixture_id']}")
            samples["stream_t6"].append(elapsed)
        full = statistics.median(samples["full_collector"])
        t4 = statistics.median(samples["stream_t4"])
        t6 = statistics.median(samples["stream_t6"])
        rows.append({
            "fixture_id": item["fixture_id"],
            "legal_moves": counts["stream_t4"],
            "full_collector_median_ms": full,
            "stream_t4_median_ms": t4,
            "stream_t4_over_full_ratio": t4 / full,
            "stream_t6_median_ms_descriptive": t6,
            "stream_t6_over_full_ratio_descriptive": t6 / full,
            "full_collector_samples_ms": samples["full_collector"],
            "stream_t4_samples_ms": samples["stream_t4"],
            "stream_t6_samples_ms": samples["stream_t6"],
        })
    ratios = [row["stream_t4_over_full_ratio"] for row in rows]
    report = {
        "experiment_id": "M-633",
        "integrity": "PASS",
        "protocol_source": "M-603_streaming_reply_microbench.py (same 5 warmups, 30 alternating paired repetitions, 12 fixtures, medians, and T4 gate)",
        "fixture_sha256": hashlib.sha256(frozen_bytes).hexdigest(),
        "warmups_per_method_fixture": WARMUPS,
        "repetitions_per_method_fixture": REPETITIONS,
        "overall_median_t4_over_full_ratio": statistics.median(ratios),
        "improved_positions_t4": sum(ratio < 1.0 for ratio in ratios),
        "median_runtime_reduction_fraction_t4": 1.0 - statistics.median(ratios),
        "hypothesis_gate_passed": statistics.median(ratios) <= 0.75 and sum(r < 1 for r in ratios) >= 8,
        "strength_inference": False,
        "positions": rows,
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "integrity", "overall_median_t4_over_full_ratio", "improved_positions_t4",
        "median_runtime_reduction_fraction_t4", "hypothesis_gate_passed",
    )}))


if __name__ == "__main__":
    main()
