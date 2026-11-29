"""EX-250: local synthetic diagnostic for the repaired EX-245 cache path."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon


WORDS = ("AT", "TA", "AA", "ATE", "EAT", "TEA", "HAT", "CAT", "ACT", "THE", "HER", "HI")
POSITION_SEEDS = tuple(range(250001, 250033))
BOOTSTRAP_SEED = 250
BOOTSTRAP_REPLICATES = 20_000


def _measure(view, cached: bool) -> dict:
    agent = SearchAgent(
        seed=245,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=1000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_depth2_movegen_context_cache=cached,
    )
    started = time.perf_counter_ns()
    move = agent.choose(view)
    elapsed_ns = time.perf_counter_ns() - started
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("search returned without diagnostics")
    return {
        "wall_ns": elapsed_ns,
        "move": repr(move),
        "full_trials": stats.depth2_trials_full,
        "fallback_trials": stats.depth2_trials_fallback_depth1,
        "cap_hit": stats.depth2_cap_hit,
        "contexts_built": stats.depth2_movegen_contexts_built,
        "contexts_reused": stats.depth2_movegen_contexts_reused,
    }


def _geomean(values: list[float]) -> float:
    return math.exp(statistics.mean(math.log(value) for value in values))


def _cluster_bootstrap_ci(position_ratios: list[float]) -> tuple[float, float]:
    rng = random.Random(BOOTSTRAP_SEED)
    samples = []
    n = len(position_ratios)
    for _ in range(BOOTSTRAP_REPLICATES):
        draw = [position_ratios[rng.randrange(n)] for _ in range(n)]
        samples.append(_geomean(draw))
    samples.sort()
    return samples[int(0.025 * len(samples))], samples[int(0.975 * len(samples))]


def run() -> dict:
    lexicon = Lexicon(WORDS)
    positions = []
    for seed in POSITION_SEEDS:
        view = Game.new(lexicon, seed=seed).public_view()
        positions.append((seed, view))

    # Warm each code path outside the measured sample.
    _measure(positions[0][1], False)
    _measure(positions[0][1], True)

    records = []
    for position_index, (seed, view) in enumerate(positions):
        repetitions = []
        for repetition in range(3):
            treatment_first = (position_index + repetition) % 2 == 1
            arms = (True, False) if treatment_first else (False, True)
            paired = {}
            for cached in arms:
                paired["treatment" if cached else "control"] = _measure(view, cached)
            repetitions.append(paired)

        # A small stable fingerprint documents the root observation without storing assets.
        board = repr(view.board.fingerprint())
        rack = "".join(sorted(tile.letter for tile in view.rack))
        fingerprint = hashlib.sha256(f"{board}|{rack}|{seed}".encode()).hexdigest()
        position_ratios = [
            row["treatment"]["wall_ns"] / row["control"]["wall_ns"]
            for row in repetitions
        ]
        records.append(
            {
                "position_seed": seed,
                "position_fingerprint": fingerprint,
                "repetitions": repetitions,
                "position_geomean_ratio": _geomean(position_ratios),
            }
        )

    position_ratios = [row["position_geomean_ratio"] for row in records]
    ci = _cluster_bootstrap_ci(position_ratios)
    all_pairs = [pair for row in records for pair in row["repetitions"]]
    invalid_pairs = [
        pair
        for pair in all_pairs
        if pair["treatment"]["move"] != pair["control"]["move"]
        or pair["treatment"]["full_trials"] != pair["control"]["full_trials"]
        or pair["treatment"]["fallback_trials"] != pair["control"]["fallback_trials"]
        or pair["treatment"]["cap_hit"]
        or pair["control"]["cap_hit"]
    ]
    reuse_positions = sum(
        all(
            pair["treatment"]["contexts_built"] > 0
            and pair["treatment"]["contexts_reused"] > pair["treatment"]["contexts_built"]
            for pair in row["repetitions"]
        )
        for row in records
    )
    ratio = _geomean(position_ratios)
    return {
        "experiment": "EX-250",
        "classification": "local synthetic runtime diagnostic; no strength evidence",
        "protocol": {
            "candidate_count": 12,
            "trials_per_candidate": 8,
            "rollout_depth": 2,
            "cap_ms": 1000.0,
            "position_seeds": list(POSITION_SEEDS),
            "repetitions_per_position": 3,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "bootstrap_replicates": BOOTSTRAP_REPLICATES,
            "lexicon_words": list(WORDS),
        },
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
        },
        "summary": {
            "positions": len(records),
            "paired_calls": len(all_pairs),
            "geomean_treatment_control_wall_ratio": ratio,
            "position_cluster_bootstrap_95_ci": list(ci),
            "median_control_ms": statistics.median(
                pair["control"]["wall_ns"] for pair in all_pairs
            )
            / 1e6,
            "median_treatment_ms": statistics.median(
                pair["treatment"]["wall_ns"] for pair in all_pairs
            )
            / 1e6,
            "invalid_pairs": len(invalid_pairs),
            "positions_passing_cache_reuse": reuse_positions,
            "speed_gate_pass": ratio <= 0.90 and ci[1] < 1.0,
            "validity_gate_pass": not invalid_pairs and reuse_positions >= 24,
        },
        "positions": records,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
    return 0 if result["summary"]["validity_gate_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
