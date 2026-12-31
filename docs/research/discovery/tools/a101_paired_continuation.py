"""A101 local development screen: paired continuation advantage model."""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, GreedyAgent  # noqa: E402
from scrabble_engine.evaluate import (  # noqa: E402
    exposure_penalty,
    leave_value,
    remaining_letters,
)
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.tiles import LETTER_VALUES  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A101_MODEL_FREEZE_2026-12-28.json"
TRAIN_EVIDENCE = DISCOVERY / "A101_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_EVIDENCE = DISCOVERY / "A101_HOLDOUT_RESULTS_2026-12-28.json"

TRAIN_ROOT_START = 8810100001
TRAIN_ROOTS = 80
TRAIN_DEAL_START = 8810200001
TRAIN_DEALS_PER_ROOT = 2
TRAIN_PAIR_RNG_START = 8810300001
TRAIN_AGENT_SEED_START = 8810400001
HOLDOUT_ROOT_START = 8810500001
HOLDOUT_ROOTS = 60
HOLDOUT_DEAL_START = 8810600001
HOLDOUT_DEALS_PER_ROOT = 4
HOLDOUT_AGENT_SEED_START = 8810700001
BOOTSTRAP_SEED = 8810800001

PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
PAIRS_PER_ROOT = 4
RIDGE_ALPHA = 10.0
FEATURE_NAMES = (
    "score",
    "leave_value",
    "placements",
    "bingo",
    "exposure",
    "blank_kept",
    "s_kept",
    "vowels",
    "leave_points",
    "duplicates",
    "main_word_len",
    "words_count",
)


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _champion(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def _move_key(move) -> tuple:
    return (
        move.kind,
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
                for p in move.placements
            )
        ),
        tuple(sorted(move.exchange)),
    )


def move_features(view, move) -> np.ndarray:
    if move.kind != "play":
        return np.zeros(len(FEATURE_NAMES), dtype=np.float64)
    tokens = remaining_letters(view.rack, move.placements)
    leave_val = leave_value(tokens, lexicon_name=view.lexicon.name)
    points = float(sum(LETTER_VALUES.get(token, 0) for token in tokens if token != "?"))
    counts = Counter(tokens)
    vowels = sum(1 for token in tokens if token in "AEIOU")
    duplicates = sum(
        max(0, count - 1) for token, count in counts.items() if token not in "SE?"
    )
    placements = len(move.placements)
    words_count = len(move.words) if move.words else 1
    main_len = len(move.main_word) if move.main_word else placements
    return np.asarray(
        [
            move.score / 50.0,
            leave_val / 20.0,
            placements / 7.0,
            1.0 if (move.score >= 50 or placements == 7) else 0.0,
            exposure_penalty(view.board, move.placements) / 10.0,
            1.0 if "?" in tokens else 0.0,
            float(counts.get("S", 0)),
            vowels / 7.0,
            points / 30.0,
            duplicates / 2.0,
            main_len / 7.0,
            words_count / 3.0,
        ],
        dtype=np.float64,
    )


def _make_root(lex, seed: int, plies: int):
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over:
            return None
        game.apply(static_equity_continuation(game))
    if game.over:
        return None
    view = game.public_view()
    if int(view.bag_count) < 20 or int(view.opponent_rack_size) <= 0:
        return None
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    if len(support) < 2 or any(move.kind != "play" for move in support):
        return None
    return view, support


def _spread_after(view, move, world_seed: int) -> int:
    game = make_public_world(view, world_seed)
    game.apply(move)
    scores = finish_terminal_world(game)
    actor = int(view.player)
    return int(scores[actor]) - int(scores[1 - actor])


def _mp(spread: float) -> float:
    return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)


def _bootstrap_ci(values, seed: int = BOOTSTRAP_SEED, resamples: int = 20000):
    rng = np.random.default_rng(seed)
    arr = np.asarray(values, dtype=np.float64)
    n = len(arr)
    draws = rng.choice(arr, size=(resamples, n), replace=True).mean(axis=1)
    return [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]


def train():
    lex = _lexicon()
    roots = []
    seed = TRAIN_ROOT_START
    while len(roots) < TRAIN_ROOTS:
        plies = PREFIX_PLIES[len(roots) % len(PREFIX_PLIES)]
        made = _make_root(lex, seed, plies)
        if made is None:
            seed += 1
            continue
        view, support = made
        agent_seed = TRAIN_AGENT_SEED_START + len(roots)
        agent_started = time.perf_counter()
        native_move = _champion(agent_seed).choose(view)
        agent_ms = (time.perf_counter() - agent_started) * 1000.0
        if not any(_move_key(native_move) == _move_key(move) for move in support):
            raise RuntimeError("native action outside top-six support")
        roots.append(
            {
                "root_index": len(roots),
                "game_seed": seed,
                "plies": plies,
                "view": view,
                "support": support,
                "native_key": _move_key(native_move),
                "agent_seed": agent_seed,
                "agent_ms": agent_ms,
            }
        )
        seed += 1
    feature_rows = []
    pair_rows = []
    pair_rng_rows = []
    total_continuations = 0
    for root in roots:
        idx = root["root_index"]
        view = root["view"]
        support = root["support"]
        pair_rng_seed = TRAIN_PAIR_RNG_START + idx
        rng = random.Random(pair_rng_seed)
        all_pairs = [
            (i, j) for i in range(len(support)) for j in range(i + 1, len(support))
        ]
        chosen_pairs = rng.sample(all_pairs, min(PAIRS_PER_ROOT, len(all_pairs)))
        needed = sorted({i for pair in chosen_pairs for i in pair})
        world_seeds = [
            TRAIN_DEAL_START + idx * TRAIN_DEALS_PER_ROOT + w
            for w in range(TRAIN_DEALS_PER_ROOT)
        ]
        features = {i: move_features(view, support[i]) for i in needed}
        means = {}
        action_spreads = {}
        for i in needed:
            spreads = [
                _spread_after(view, support[i], world_seed)
                for world_seed in world_seeds
            ]
            total_continuations += len(spreads)
            action_spreads[i] = spreads
            means[i] = statistics.fmean(spreads)
        feature_rows.append(
            {
                "root_index": idx,
                "game_seed": root["game_seed"],
                "agent_seed": root["agent_seed"],
                "pair_rng_seed": pair_rng_seed,
                "world_seeds": world_seeds,
                "support_scores": [int(m.score) for m in support],
                "features": {
                    str(i): [float(x) for x in features[i]] for i in needed
                },
                "mean_spreads": {str(i): float(means[i]) for i in needed},
                "action_spreads": {
                    str(i): [int(x) for x in action_spreads[i]] for i in needed
                },
            }
        )
        for i, j in chosen_pairs:
            xi = features[i]
            xj = features[j]
            spreads_i = action_spreads[i]
            spreads_j = action_spreads[j]
            pair_rows.append(
                {
                    "root_index": idx,
                    "pair_rng_seed": pair_rng_seed,
                    "i": int(i),
                    "j": int(j),
                    "x": [float(v) for v in (xi - xj)],
                    "y": float(
                        statistics.fmean(spreads_i) - statistics.fmean(spreads_j)
                    ),
                }
            )
        pair_rng_rows.append(pair_rng_seed)
    X = np.asarray([row["x"] for row in pair_rows], dtype=np.float64)
    y = np.asarray([row["y"] for row in pair_rows], dtype=np.float64)
    weights = np.linalg.solve(
        X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y
    )
    pred = X @ weights
    residual = pred - y
    freeze = {
        "schema": "mitsake-a101-paired-continuation-model/v1",
        "frozen": True,
        "feature_names": list(FEATURE_NAMES),
        "weights": [float(v) for v in weights],
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_root_start": TRAIN_ROOT_START,
            "train_roots": TRAIN_ROOTS,
            "train_deal_start": TRAIN_DEAL_START,
            "train_deals_per_root": TRAIN_DEALS_PER_ROOT,
            "train_pair_rng_start": TRAIN_PAIR_RNG_START,
            "train_agent_seed_start": TRAIN_AGENT_SEED_START,
            "holdout_root_start": HOLDOUT_ROOT_START,
            "holdout_roots": HOLDOUT_ROOTS,
            "holdout_deal_start": HOLDOUT_DEAL_START,
            "holdout_deals_per_root": HOLDOUT_DEALS_PER_ROOT,
            "holdout_agent_seed_start": HOLDOUT_AGENT_SEED_START,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        "training": {
            "roots": len(roots),
            "pairs": len(pair_rows),
            "continuations": total_continuations,
            "pair_y_mean": float(y.mean()),
            "pair_y_std": float(y.std(ddof=1)) if len(y) > 1 else 0.0,
            "train_rmse": float(math.sqrt(float(np.mean(residual**2)))),
            "train_sign_accuracy": float(np.mean((pred >= 0) == (y >= 0))),
            "actual_game_seed_min": min(r["game_seed"] for r in roots),
            "actual_game_seed_max": max(r["game_seed"] for r in roots),
            "actual_deal_seed_min": min(
                s
                for row in feature_rows
                for s in row["world_seeds"]
            ),
            "actual_deal_seed_max": max(
                s
                for row in feature_rows
                for s in row["world_seeds"]
            ),
            "mean_native_decision_ms": statistics.fmean(
                r["agent_ms"] for r in roots
            ),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    TRAIN_EVIDENCE.write_text(
        json.dumps(
            {
                "schema": "mitsake-a101-training-evidence/v1",
                "pairs": pair_rows,
                "roots": feature_rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(freeze, indent=2), flush=True)


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError(FREEZE_PATH)
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    weights = np.asarray(freeze["weights"], dtype=np.float64)
    roots = []
    seed = HOLDOUT_ROOT_START
    while len(roots) < HOLDOUT_ROOTS:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        made = _make_root(lex, seed, plies)
        if made is None:
            seed += 1
            continue
        view, support = made
        agent_seed = HOLDOUT_AGENT_SEED_START + idx
        native_move = _champion(agent_seed).choose(view)
        if not any(_move_key(native_move) == _move_key(move) for move in support):
            raise RuntimeError("native holdout action outside top-six support")
        native_index = next(
            i for i, move in enumerate(support) if _move_key(move) == _move_key(native_move)
        )
        features = np.asarray(
            [move_features(view, move) for move in support], dtype=np.float64
        )
        select_started = time.perf_counter_ns()
        scores = features @ weights
        model_index = max(range(len(support)), key=lambda i: (scores[i], -i))
        model_move = support[model_index]
        guard_override = False
        if model_move.score < support[0].score:
            model_index = 0
            model_move = support[0]
            guard_override = True
        select_ms = (time.perf_counter_ns() - select_started) / 1_000_000.0
        roots.append(
            {
                "root_index": idx,
                "game_seed": seed,
                "plies": plies,
                "view": view,
                "support": support,
                "native_index": native_index,
                "model_index": model_index,
                "features": features,
                "model_scores": [float(v) for v in scores],
                "guard_override": guard_override,
                "select_ms": select_ms,
                "agent_seed": agent_seed,
            }
        )
        seed += 1
    rows = []
    for root in roots:
        idx = root["root_index"]
        view = root["view"]
        support = root["support"]
        world_seeds = [
            HOLDOUT_DEAL_START + idx * HOLDOUT_DEALS_PER_ROOT + w
            for w in range(HOLDOUT_DEALS_PER_ROOT)
        ]
        spreads = {}
        for i, move in enumerate(support):
            spreads[i] = [
                _spread_after(view, move, world_seed) for world_seed in world_seeds
            ]
        means = {
            i: statistics.fmean(values) for i, values in spreads.items()
        }
        best_mean = max(means.values())
        native_index = root["native_index"]
        model_index = root["model_index"]
        model_spreads = spreads[model_index]
        native_spreads = spreads[native_index]
        paired_spreads = [
            m - n for m, n in zip(model_spreads, native_spreads)
        ]
        paired_mp = [
            _mp(m) - _mp(n) for m, n in zip(model_spreads, native_spreads)
        ]
        rows.append(
            {
                "root_index": idx,
                "game_seed": root["game_seed"],
                "agent_seed": root["agent_seed"],
                "world_seeds": world_seeds,
                "native_index": native_index,
                "model_index": model_index,
                "switched": model_index != native_index,
                "guard_override": bool(root["guard_override"]),
                "select_ms": float(root["select_ms"]),
                "native_mean_spread": float(means[native_index]),
                "model_mean_spread": float(means[model_index]),
                "best_mean_spread": float(best_mean),
                "regret_native": float(best_mean - means[native_index]),
                "regret_model": float(best_mean - means[model_index]),
                "paired_spread": float(statistics.fmean(paired_spreads)),
                "paired_mp": float(statistics.fmean(paired_mp)),
                "spreads_by_action": {
                    str(i): [int(x) for x in values] for i, values in spreads.items()
                },
                "features": [
                    [float(x) for x in row]
                    for row in root["features"].tolist()
                ],
                "model_scores": root["model_scores"],
            }
        )
    n = len(rows)
    paired_spread_mean = statistics.fmean(r["paired_spread"] for r in rows)
    paired_spread_ci = _bootstrap_ci([r["paired_spread"] for r in rows])
    paired_mp_mean = statistics.fmean(r["paired_mp"] for r in rows)
    paired_mp_ci = _bootstrap_ci([r["paired_mp"] for r in rows])
    regret_native_mean = statistics.fmean(r["regret_native"] for r in rows)
    regret_model_mean = statistics.fmean(r["regret_model"] for r in rows)
    switches = sum(1 for r in rows if r["switched"])
    switch_rate = switches / n if n else 0.0
    select_ms_values = [r["select_ms"] for r in rows]
    gates = {
        "lower_top_choice_regret": regret_model_mean < regret_native_mean,
        "paired_all_root_spread_ci95_lower_gt_0": paired_spread_ci[0] > 0.0,
        "mp_delta_ge_0": paired_mp_mean >= 0.0,
        "eligible_switch_rate_ge_0.05": switch_rate >= 0.05,
        "all_roots_completed": n == HOLDOUT_ROOTS,
        "clean_model_decision_timing": max(select_ms_values) < 5.0,
    }
    result = {
        "schema": "mitsake-a101-holdout-results/v1",
        "status": "passed" if all(gates.values()) else "failed",
        "gates": gates,
        "holdout_roots": n,
        "holdout_deals_per_root": HOLDOUT_DEALS_PER_ROOT,
        "training_pairs": freeze["training"]["pairs"],
        "regret_native_mean": float(regret_native_mean),
        "regret_model_mean": float(regret_model_mean),
        "regret_difference_model_minus_native": float(
            regret_model_mean - regret_native_mean
        ),
        "paired_spread_mean": float(paired_spread_mean),
        "paired_spread_ci95": paired_spread_ci,
        "paired_mp_mean": float(paired_mp_mean),
        "paired_mp_ci95": paired_mp_ci,
        "switches": switches,
        "switch_rate": float(switch_rate),
        "guard_overrides": sum(1 for r in rows if r["guard_override"]),
        "select_ms_mean": float(statistics.fmean(select_ms_values)),
        "select_ms_max": float(max(select_ms_values)),
        "rows": rows,
    }
    HOLDOUT_EVIDENCE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "rows"}, indent=2
        ),
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("train", "holdout"), required=True)
    args = parser.parse_args()
    if args.stage == "train":
        train()
    else:
        holdout()


if __name__ == "__main__":
    main()
