"""EX-251: paired cache timing on preregistered playable synthetic openings."""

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
from scrabble_engine.moves import generate_plays


WORDS = ("AT", "TA", "AA", "ATE", "EAT", "TEA", "HAT", "CAT", "ACT", "THE", "HER", "HI")
SEED_START = 251001
SEED_END = 251256
ELIGIBLE_POSITIONS = 32
BOOTSTRAP_SEED = 251
BOOTSTRAP_REPLICATES = 20_000


def _choose(view, cached: bool) -> dict:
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
    wall_ns = time.perf_counter_ns() - started
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("search returned without diagnostics")
    return {
        "wall_ns": wall_ns,
        "move": repr(move),
        "full_trials": stats.depth2_trials_full,
        "fallback_trials": stats.depth2_trials_fallback_depth1,
        "cap_hit": stats.depth2_cap_hit,
        "contexts_built": stats.depth2_movegen_contexts_built,
        "contexts_reused": stats.depth2_movegen_contexts_reused,
    }


def _geomean(values: list[float]) -> float:
    return math.exp(statistics.mean(math.log(value) for value in values))


def _bootstrap_ci(ratios: list[float]) -> tuple[float, float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(ratios)
    draws = sorted(
        _geomean([ratios[rng.randrange(n)] for _ in range(n)])
        for _ in range(BOOTSTRAP_REPLICATES)
    )
    return draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws))]


def run() -> dict:
    lexicon = Lexicon(WORDS)
    accepted = []
    rejected = []
    for seed in range(SEED_START, SEED_END + 1):
        view = Game.new(lexicon, seed=seed).public_view()
        legal_root_count = len(generate_plays(view.board, view.rack, lexicon))
        if legal_root_count:
            accepted.append((seed, view, legal_root_count))
            if len(accepted) == ELIGIBLE_POSITIONS:
                break
        else:
            rejected.append(seed)

    if len(accepted) != ELIGIBLE_POSITIONS:
        return {
            "experiment": "EX-251",
            "classification": "fixture feasibility stop before timing",
            "protocol": {"seed_start": SEED_START, "seed_end": SEED_END},
            "summary": {
                "eligible_positions": len(accepted),
                "required_positions": ELIGIBLE_POSITIONS,
                "timing_started": False,
            },
            "accepted_seeds": [seed for seed, _, _ in accepted],
            "rejected_seeds": rejected,
        }

    _choose(accepted[0][1], False)
    _choose(accepted[0][1], True)
    positions = []
    for index, (seed, view, legal_count) in enumerate(accepted):
        repetitions = []
        for repetition in range(3):
            treatment_first = (index + repetition) % 2 == 1
            paired = {}
            for cached in ((True, False) if treatment_first else (False, True)):
                paired["treatment" if cached else "control"] = _choose(view, cached)
            repetitions.append(paired)
        fingerprint = hashlib.sha256(
            f"{view.board.fingerprint()}|{''.join(sorted(t.letter for t in view.rack))}|{seed}".encode()
        ).hexdigest()
        ratios = [p["treatment"]["wall_ns"] / p["control"]["wall_ns"] for p in repetitions]
        positions.append(
            {
                "seed": seed,
                "legal_root_count": legal_count,
                "fingerprint": fingerprint,
                "repetitions": repetitions,
                "position_geomean_ratio": _geomean(ratios),
            }
        )

    ratios = [p["position_geomean_ratio"] for p in positions]
    pairs = [pair for position in positions for pair in position["repetitions"]]
    invalid = sum(
        pair["treatment"]["move"] != pair["control"]["move"]
        or pair["treatment"]["full_trials"] != pair["control"]["full_trials"]
        or pair["treatment"]["fallback_trials"] != pair["control"]["fallback_trials"]
        or pair["treatment"]["cap_hit"]
        or pair["control"]["cap_hit"]
        for pair in pairs
    )
    reuse_positions = sum(
        all(
            row["treatment"]["contexts_built"] > 0
            and row["treatment"]["contexts_reused"] > row["treatment"]["contexts_built"]
            for row in position["repetitions"]
        )
        for position in positions
    )
    ratio = _geomean(ratios)
    ci = _bootstrap_ci(ratios)
    return {
        "experiment": "EX-251",
        "classification": "local synthetic runtime diagnostic; no strength evidence",
        "environment": {"python": sys.version, "platform": platform.platform()},
        "protocol": {
            "words": list(WORDS),
            "seed_start": SEED_START,
            "seed_end": SEED_END,
            "eligible_positions": ELIGIBLE_POSITIONS,
            "accepted_seeds": [seed for seed, _, _ in accepted],
            "rejected_seeds_scanned": rejected,
            "repetitions_per_position": 3,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        },
        "summary": {
            "positions": len(positions),
            "paired_calls": len(pairs),
            "geomean_treatment_control_wall_ratio": ratio,
            "position_cluster_bootstrap_95_ci": list(ci),
            "median_control_ms": statistics.median(p["control"]["wall_ns"] for p in pairs) / 1e6,
            "median_treatment_ms": statistics.median(p["treatment"]["wall_ns"] for p in pairs) / 1e6,
            "invalid_pairs": invalid,
            "positions_passing_cache_reuse": reuse_positions,
            "validity_gate_pass": invalid == 0 and reuse_positions >= 24,
            "speed_gate_pass": ratio <= 0.90 and ci[1] < 1.0,
        },
        "positions_data": positions,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
    return 0 if result["summary"].get("validity_gate_pass", False) else 2


if __name__ == "__main__":
    raise SystemExit(main())
