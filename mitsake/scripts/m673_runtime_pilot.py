"""Timing-only, locally generated feasibility pilot for M673's native adapter."""
from __future__ import annotations

import argparse
import json
import platform
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))

from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.robust_reply_diagnostic import (
    M673_REPLY_MODELS,
    evaluate_reply_model_world,
)
from scrabble_engine.tiles import Tile

REGISTERED_CALLS_PER_ROOT = {
    "max_score": 4_608,
    "score_top3_uniform": 3_456,
    "equity_softmax_all": 3_456,
}


def rack_world(view, seed: int) -> list[Tile]:
    pool = [token for token, count in Counter(view.unseen).items() for _ in range(count)]
    random.Random(seed).shuffle(pool)
    return [Tile("?", True) if token == "?" else Tile(token) for token in pool[:view.opponent_rack_size]]


def run(seeds: list[int], output: Path) -> dict:
    lexicon_path = default_lexicon_path().resolve()
    lexicon = get_cached_lexicon(str(lexicon_path))
    initialization_started = time.perf_counter()
    _ensure_trie(lexicon)
    native_init_seconds = time.perf_counter() - initialization_started

    # Warm all reply branches on one fixed local fixture; exclude warm-up from timings.
    warm_game = Game.new(lexicon, seed=seeds[0])
    warm_view = warm_game.public_view()
    warm_moves = generate_plays(warm_view.board, warm_view.rack, lexicon)
    if not warm_moves:
        raise RuntimeError("warm-up fixture has no legal opening")
    warm_rack = rack_world(warm_view, seeds[0] * 100_000 + 17)
    for index, model in enumerate(M673_REPLY_MODELS):
        evaluate_reply_model_world(
            warm_view, warm_moves[0], warm_rack, reply_model=model,
            rng_seed=seeds[0] * 100_000 + index,
        )

    measurements: dict[str, list[float]] = {model: [] for model in M673_REPLY_MODELS}
    by_seed: dict[int, dict[str, list[float]]] = {
        seed: {model: [] for model in M673_REPLY_MODELS} for seed in seeds
    }
    states: list[dict] = []
    for game_seed in seeds:
        game = Game.new(lexicon, seed=game_seed)
        for ply in range(28):
            if ply % 3 == 0:
                view = game.public_view()
                legal = generate_plays(view.board, view.rack, lexicon)
                if not legal:
                    break
                ranked = sorted(
                    legal,
                    key=lambda move: (
                        equity(view.board, view.rack, move, lexicon_name=lexicon.name),
                        move.score,
                        move.placement_key(),
                    ),
                    reverse=True,
                )[:12]
                rack = rack_world(view, game_seed * 100_000 + ply * 101 + 31)
                state_times: list[float] = []
                for action_index, move in enumerate(ranked):
                    for model in M673_REPLY_MODELS:
                        started = time.perf_counter()
                        evaluate_reply_model_world(
                            view,
                            move,
                            rack,
                            reply_model=model,
                            rng_seed=game_seed * 100_000 + ply * 1_000 + action_index,
                        )
                        elapsed = time.perf_counter() - started
                        measurements[model].append(elapsed)
                        by_seed[game_seed][model].append(elapsed)
                        state_times.append(elapsed)
                states.append({
                    "game_seed": game_seed,
                    "ply": ply,
                    "board_tiles": view.board._placed_count,
                    "bag_count": view.bag_count,
                    "legal_root_moves": len(legal),
                    "actions_timed": len(ranked),
                    "calls": len(state_times),
                    "mean_seconds": statistics.mean(state_times),
                    "max_seconds": max(state_times),
                })
            view = game.public_view()
            legal = generate_plays(view.board, view.rack, lexicon)
            if not legal:
                break
            game.apply(legal[0])

    all_times = [seconds for values in measurements.values() for seconds in values]
    weighted_projection = sum(
        statistics.mean(measurements[model]) * count * 30
        for model, count in REGISTERED_CALLS_PER_ROOT.items()
    )
    per_seed_projection = {
        str(seed): sum(
            statistics.mean(by_seed[seed][model]) * count * 30
            for model, count in REGISTERED_CALLS_PER_ROOT.items()
        ) / 3600.0
        for seed in seeds
    }
    result = {
        "experiment": "M673",
        "purpose": "Tier-1 runtime only; synthetic local trajectories, no Macondo data or competitive seeds",
        "fixture_policy": "Game.new per fixture seed; first legal play each turn; time 12 static-equity-ranked root actions every third ply through ply 27",
        "fixture_seeds": seeds,
        "lexicon_path": str(lexicon_path),
        "models": list(M673_REPLY_MODELS),
        "registered_calls_per_root": REGISTERED_CALLS_PER_ROOT,
        "native_initialization_seconds_excluded_from_trial_times": native_init_seconds,
        "measurement_count_by_model": {model: len(values) for model, values in measurements.items()},
        "mean_seconds_by_model": {model: statistics.mean(values) for model, values in measurements.items()},
        "p95_seconds_by_model": {
            model: sorted(values)[min(len(values) - 1, int(0.95 * (len(values) - 1)))]
            for model, values in measurements.items()
        },
        "overall_mean_seconds": statistics.mean(all_times),
        "overall_p95_seconds": sorted(all_times)[min(len(all_times) - 1, int(0.95 * (len(all_times) - 1)))],
        "weighted_full_workload_projection_seconds": weighted_projection,
        "weighted_full_workload_projection_hours": weighted_projection / 3600.0,
        "per_fixture_seed_weighted_projection_hours": per_seed_projection,
        "target_evaluation_cap_seconds": 10_800,
        "platform": platform.platform(),
        "python": sys.version,
        "states": states,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="+", default=[31, 73, 101])
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-673_runtime_pilot.json",
    )
    args = parser.parse_args()
    result = run(args.seeds, args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "states"}, indent=2))


if __name__ == "__main__":
    main()
