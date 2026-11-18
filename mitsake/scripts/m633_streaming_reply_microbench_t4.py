"""Preregistered M603 native full-support reply microbenchmark."""

from __future__ import annotations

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
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-633_runtime_t4_results.json"
WARMUPS = 5
REPETITIONS = 30
TEMPERATURE = 4.0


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
    if method == "stream":
        play, count = native_sample_softmax_reply(
            board, rack, lexicon, temperature=TEMPERATURE, seed=seed
        )
        if play is None:
            raise RuntimeError("fixture unexpectedly had no sampled play")
    else:
        all_plays = native_topk_static_equity(board, rack, lexicon, k=2 * sys.maxsize + 1)
        count = len(all_plays)
        if not all_plays:
            raise RuntimeError("fixture unexpectedly had no legal plays")
    elapsed = (time.perf_counter_ns() - started) / 1_000_000
    return count, elapsed


def main() -> None:
    frozen = json.loads(FIXTURES.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for item in frozen["fixtures"]:
        board, rack = decode_fixture(item)
        counts = {}
        for method in ("full_collector", "stream"):
            for index in range(WARMUPS):
                count, _ = call(method, board, rack, lexicon, item["rack_seed"] + index)
                counts[method] = count
        if counts["full_collector"] != counts["stream"] or counts["stream"] != item["legal_moves"]:
            raise RuntimeError(f"legal action count mismatch for {item['fixture_id']}: {counts}")
        samples = {"full_collector": [], "stream": []}
        for index in range(REPETITIONS):
            order = ("full_collector", "stream") if index % 2 == 0 else ("stream", "full_collector")
            for method in order:
                count, elapsed = call(method, board, rack, lexicon, item["rack_seed"] + 1000 + index)
                if count != counts[method]:
                    raise RuntimeError(f"unstable action count in {item['fixture_id']}")
                samples[method].append(elapsed)
        baseline = statistics.median(samples["full_collector"])
        stream = statistics.median(samples["stream"])
        rows.append({
            "fixture_id": item["fixture_id"],
            "legal_moves": counts["stream"],
            "full_collector_median_ms": baseline,
            "stream_median_ms": stream,
            "stream_over_full_ratio": stream / baseline,
            "full_collector_samples_ms": samples["full_collector"],
            "stream_samples_ms": samples["stream"],
            "retained_reply_count_full_collector": counts["full_collector"],
            "retained_reply_count_stream": 1,
            "full_equity_evaluations_each": counts["stream"],
        })
    ratios = [row["stream_over_full_ratio"] for row in rows]
    report = {
        "experiment_id": "M-603",
        "integrity": "PASS",
        "fixture_sha256": __import__("hashlib").sha256(FIXTURES.read_bytes()).hexdigest(),
        "warmups_per_method_fixture": WARMUPS,
        "repetitions_per_method_fixture": REPETITIONS,
        "overall_median_ratio": statistics.median(ratios),
        "improved_positions": sum(ratio < 1.0 for ratio in ratios),
        "median_runtime_reduction_fraction": 1.0 - statistics.median(ratios),
        "positions": rows,
        "hypothesis_gate_passed": statistics.median(ratios) <= 0.75 and sum(r < 1 for r in ratios) >= 8,
        "strength_inference": False,
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "integrity", "overall_median_ratio", "improved_positions",
        "median_runtime_reduction_fraction", "hypothesis_gate_passed",
    )}))


if __name__ == "__main__":
    main()
