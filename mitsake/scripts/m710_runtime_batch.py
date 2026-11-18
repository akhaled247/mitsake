"""One-shot parity/latency panel for exact native max-reply batching."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import RandomAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays, native_max_play_score_batch
from scrabble_engine.opponent_belief import _sample_tokens
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.tiles import Tile

SEEDS = tuple(range(7100201, 7100221))
EXPERIMENTS = AI_VAULT_ROOT / "experiments"
FREEZE = EXPERIMENTS / "M-710_implementation_freeze.json"
OUTPUT = EXPERIMENTS / "M-710_runtime_results.json"


def source_state(seed, lexicon):
    game = Game.new(lexicon, seed=seed)
    agents = [RandomAgent(seed=seed * 2 + player) for player in range(2)]
    for _ in range(12):
        if game.over:
            raise RuntimeError(f"M710 game ended before snapshot: {seed}")
        player = game.turn
        game.apply(agents[player].choose(game.public_view()))
    game.assert_tile_invariant()
    return game.public_view()


def racks_for(view, seed):
    if view.opponent_rack_size != 7:
        raise RuntimeError(f"M710 expected seven-tile rack support at seed {seed}")
    rng = random.Random(seed * 101 + 31)
    racks = []
    for _ in range(16):
        tokens = _sample_tokens(Counter(view.unseen), 7, rng)
        if tokens is None:
            raise RuntimeError("M710 physical rack proposal failed")
        racks.append([Tile("?", True) if token == "?" else Tile(token) for token in tokens])
    return racks


def reference(board, racks, lexicon):
    results = []
    for rack in racks:
        plays = native_list_plays(board, rack, lexicon)
        results.append((max((move.score for move in plays), default=0), len(plays)))
    return results


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M710 result: {OUTPUT}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise RuntimeError("M710 source freeze status mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for index, seed in enumerate(SEEDS):
        view = source_state(seed, lexicon)
        racks = racks_for(view, seed)
        expected = reference(view.board, racks, lexicon)
        actual = native_max_play_score_batch(view.board, racks, lexicon)
        observed = [(result.max_score, result.count) for result in actual]
        if observed != expected:
            raise AssertionError(f"M710 max-score/count mismatch at seed {seed}")
        # Warm both paths outside timed repetitions.
        reference(view.board, racks, lexicon)
        native_max_play_score_batch(view.board, racks, lexicon)
        rng = random.Random(seed * 103 + 47)
        reference_times = []
        batch_times = []
        for _ in range(5):
            order = ("reference", "batch") if rng.randrange(2) == 0 else ("batch", "reference")
            for arm in order:
                started = time.perf_counter()
                if arm == "reference":
                    reference(view.board, racks, lexicon)
                    reference_times.append(time.perf_counter() - started)
                else:
                    native_max_play_score_batch(view.board, racks, lexicon)
                    batch_times.append(time.perf_counter() - started)
        reference_median = statistics.median(reference_times)
        batch_median = statistics.median(batch_times)
        rows.append({
            "seed": seed,
            "ply": 12,
            "board_tiles": view.board.tile_count(),
            "rack_support_count": len(racks),
            "reference_median_seconds": reference_median,
            "batch_median_seconds": batch_median,
            "paired_median_ratio": batch_median / reference_median,
            "exact_score_and_count_parity": True,
        })
        print(json.dumps(rows[-1], sort_keys=True), flush=True)
    ratios = [row["paired_median_ratio"] for row in rows]
    sorted_ratios = sorted(ratios)
    p90 = sorted_ratios[math_ceil_index(0.90, len(sorted_ratios))]
    summary = {
        "median_paired_ratio": statistics.median(ratios),
        "state_wins": sum(ratio < 1.0 for ratio in ratios),
        "p90_paired_ratio": p90,
        "exact_parity_all": all(row["exact_score_and_count_parity"] for row in rows),
    }
    gates = {
        "exact_parity": summary["exact_parity_all"],
        "median_ratio_le_080": summary["median_paired_ratio"] <= 0.80,
        "at_least_15_state_wins": summary["state_wins"] >= 15,
        "p90_ratio_lt_110": summary["p90_paired_ratio"] < 1.10,
    }
    payload = {
        "experiment": "M710",
        "stage": "Tier2 exact max-reply parity and runtime",
        "freeze_sha256": freeze["freeze_sha256"],
        "seeds": list(SEEDS),
        "rows": rows,
        "summary": summary,
        "gates": gates,
        "tier2_pass": all(gates.values()),
    }
    payload["results_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUTPUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))
    print(f"artifact={OUTPUT}")


def math_ceil_index(fraction, count):
    import math

    return min(count - 1, max(0, math.ceil(fraction * count) - 1))


if __name__ == "__main__":
    main()
