"""SLATE-PRICE: evaluate a better fallback after score-guard veto (default-off)."""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import (  # noqa: E402
    equity,
    exposure_penalty,
    leave_value,
    remaining_letters,
)
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
)
from scrabble_engine.tiles import LETTER_VALUES  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULTS_PATH = DISCOVERY / "SLATE_PRICE_RESULTS_2026-12-28.json"
GAME_START = 9130000001
GAMES = 512
PRESELECT_SEED = 9130009001
LABEL_WORLD_START = 9130100001
EVAL_WORLD_START = 9130200001
BOOTSTRAP_SEED = 9130999001
LABEL_WORLDS = 4
EVAL_WORLDS = 16
K_FOLDS = 5
RIDGE_ALPHA = 1.0
WITHIN_STATIC_POINTS = 2.0
PREFIX_MAX_PLIES = 200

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


def _reply_aware_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=1,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=False,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=1000.0,
        search_decision_deadline_reserve_ms=50.0,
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


def _preselect(game_index: int):
    rng = random.Random(PRESELECT_SEED + game_index)
    return rng.randrange(2), rng.randint(2, 7)


def _feature_vector(view, move) -> list[float]:
    if move.kind != "play":
        return [0.0] * len(FEATURE_NAMES)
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
    return [
        float(move.score) / 50.0,
        float(leave_val) / 20.0,
        float(placements) / 7.0,
        1.0 if (move.score >= 50 or placements == 7) else 0.0,
        float(exposure_penalty(view.board, move.placements)) / 10.0,
        1.0 if "?" in tokens else 0.0,
        float(counts.get("S", 0)),
        float(vowels) / 7.0,
        float(points) / 30.0,
        float(duplicates) / 2.0,
        float(main_len) / 7.0,
        float(words_count) / 3.0,
    ]


def _replay_to_root(game_seed: int, actor: int, own_turn: int, get_action: bool = True):
    lex = _lexicon()
    game = Game.new(lex, seed=game_seed)
    agents = [_champion(game_seed * 10), _champion(game_seed * 10 + 1)]
    own_count = 0
    plies = 0
    while not game.over:
        if game.turn == actor:
            own_count += 1
            if own_count == own_turn:
                view = game.public_view()
                if int(view.bag_count) < 20:
                    return ("bag_lt20", view, None, agents[actor], plies)
                action = agents[actor].choose(view) if get_action else None
                return ("eligible", view, action, agents[actor], plies)
        view = game.public_view()
        move = agents[game.turn].choose(view)
        game.apply(move)
        plies += 1
        if plies > PREFIX_MAX_PLIES:
            raise RuntimeError(f"SLATE-PRICE replay exceeded {PREFIX_MAX_PLIES}")
    return ("unreached", None, None, None, plies)


def _opponent_exposure(view, move, world_seed: int) -> float:
    game = make_public_world(view, world_seed)
    game.apply(move)
    if game.over:
        return 0.0
    opp_view = game.public_view()
    score = native_max_play_score(opp_view.board, opp_view.rack, opp_view.lexicon).max_score
    return float(score)


def _stage1_one(task):
    game_index, game_seed = task
    actor, own_turn = _preselect(game_index)
    t0 = time.perf_counter()
    status, view, incumbent_move, agent, plies = _replay_to_root(
        game_seed, actor, own_turn, get_action=True
    )
    row = {
        "game_index": int(game_index),
        "game_seed": int(game_seed),
        "actor": int(actor),
        "own_turn": int(own_turn),
        "status": status,
        "plies": int(plies),
    }
    if status != "eligible":
        row["elapsed_pass1_s"] = time.perf_counter() - t0
        return row
    if agent is None or incumbent_move is None:
        raise RuntimeError("missing champion root action")
    if int(view.bag_count) < 20:
        row["status"] = "bag_lt20"
        row["elapsed_pass1_s"] = time.perf_counter() - t0
        return row
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    if not support or any(m.kind != "play" for m in support):
        row["status"] = "incomplete_support"
        row["elapsed_pass1_s"] = time.perf_counter() - t0
        return row
    estimates = list(getattr(agent, "last_native_rollout_candidate_estimates", []) or [])
    if len(estimates) != len(support):
        row["status"] = "incomplete_estimates"
        row["estimate_count"] = len(estimates)
        row["elapsed_pass1_s"] = time.perf_counter() - t0
        return row
    floor = int(support[0].score)
    feasible_idx = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if not feasible_idx:
        raise RuntimeError("empty feasible support")
    raw_idx = max(
        range(len(support)),
        key=lambda i: (float(estimates[i][1]), -i),
    )
    veto = int(support[raw_idx].score) < floor
    incumbent_idx = None
    incumbent_key = _move_key(incumbent_move)
    for i, m in enumerate(support):
        if _move_key(m) == incumbent_key:
            incumbent_idx = i
            break
    if incumbent_idx is None:
        raise RuntimeError("champion action outside support")
    expected_incumbent = 0 if veto else raw_idx
    expected_mismatch = incumbent_idx != expected_incumbent
    if expected_mismatch:
        # Keep the observed champion action, record for integrity audit.
        pass
    equity_rank1 = float(
        equity(view.board, view.rack, support[0], lexicon_name=view.lexicon.name)
    )
    equities = [
        float(equity(view.board, view.rack, m, lexicon_name=view.lexicon.name))
        for m in support
    ]
    within2_idx = [
        i
        for i in feasible_idx
        if equity_rank1 - equities[i] <= WITHIN_STATIC_POINTS + 1e-9
    ]
    if 0 not in within2_idx:
        within2_idx = [0] + within2_idx
    forecast_rows = []
    for i in feasible_idx:
        move = support[i]
        targets = [
            _opponent_exposure(
                view,
                move,
                LABEL_WORLD_START + game_index * LABEL_WORLDS + w,
            )
            for w in range(LABEL_WORLDS)
        ]
        forecast_rows.append(
            {
                "action_index": int(i),
                "features": _feature_vector(view, move),
                "target_exposure": float(statistics.fmean(targets)),
            }
        )
    row.update(
        {
            "bag_count": int(view.bag_count),
            "floor": floor,
            "support_count": len(support),
            "feasible_indices": feasible_idx,
            "feasible_count": len(feasible_idx),
            "within2_indices": within2_idx,
            "support_scores": [int(m.score) for m in support],
            "support_equities": equities,
            "rollout_means": [float(e[1]) for e in estimates],
            "raw_winner_index": int(raw_idx),
            "veto": bool(veto),
            "incumbent_index": int(incumbent_idx),
            "expected_incumbent_index": int(expected_incumbent),
            "incumbent_mismatch": bool(expected_mismatch),
            "forecast_rows": forecast_rows,
        }
    )
    row["elapsed_pass1_s"] = time.perf_counter() - t0
    return row


def _fit_ridge(train_rows):
    X = np.asarray([r["features"] for r in train_rows], dtype=np.float64)
    y = np.asarray([r["target_exposure"] for r in train_rows], dtype=np.float64)
    Xa = np.concatenate((np.ones((len(X), 1), dtype=np.float64), X), axis=1)
    pen = np.eye(Xa.shape[1], dtype=np.float64) * RIDGE_ALPHA
    pen[0, 0] = 0.0
    lhs = Xa.T @ Xa + pen
    rhs = Xa.T @ y
    return np.linalg.solve(lhs, rhs)


def _predict_ridge(w, features):
    x = np.concatenate(([1.0], np.asarray(features, dtype=np.float64)))
    return float(w @ x)


def _static_eval_spread(view, action, world_seed: int, actor: int) -> float:
    game = make_public_world(view, world_seed)
    game.apply(action)
    scores = finish_terminal_world(game)
    return float(int(scores[actor]) - int(scores[1 - actor]))


def _reply_aware_eval_spread(view, action, world_seed: int, actor: int) -> float:
    game = make_public_world(view, world_seed)
    game.apply(action)
    agents = [
        _reply_aware_agent(world_seed * 10),
        _reply_aware_agent(world_seed * 10 + 1),
    ]
    plies = len(game.history)
    while not game.over:
        current = game.public_view()
        move = agents[int(current.player)].choose(current)
        game.apply(move)
        plies += 1
        if plies > 220:
            raise RuntimeError("SLATE-PRICE reply-aware continuation exceeded plies")
    return float(int(game.scores[actor]) - int(game.scores[1 - actor]))


def _stage2_one(task):
    meta = task
    game_index = int(meta["game_index"])
    game_seed = int(meta["game_seed"])
    actor = int(meta["actor"])
    own_turn = int(meta["own_turn"])
    if meta.get("status") != "eligible":
        return {
            "game_index": game_index,
            "game_seed": game_seed,
            "actor": actor,
            "own_turn": own_turn,
            "status": meta.get("status"),
            "veto": False,
        }
    t0 = time.perf_counter()
    status, view, _action, _agent, _plies = _replay_to_root(
        game_seed, actor, own_turn, get_action=False
    )
    if status != "eligible":
        raise RuntimeError(f"root status changed in pass2 seed={game_seed}")
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    policy_indices = {
        "treatment": int(meta["treatment_index"]),
        "rank_one": int(meta["rank_one_index"]),
        "tie_order_placebo": int(meta["tie_order_placebo_index"]),
        "constrained_rollout": int(meta["constrained_rollout_index"]),
    }
    floor = int(meta["floor"])
    for name, idx in policy_indices.items():
        if int(support[idx].score) < floor:
            raise RuntimeError(
                f"floor breach policy={name} idx={idx} seed={game_seed}"
            )
    unique_indices = sorted(set(policy_indices.values()))
    c1 = {i: [] for i in unique_indices}
    c2 = {i: [] for i in unique_indices}
    for w in range(EVAL_WORLDS):
        world_seed = EVAL_WORLD_START + game_index * EVAL_WORLDS + w
        for idx in unique_indices:
            action = support[idx]
            c1[idx].append(_static_eval_spread(view, action, world_seed, actor))
            c2[idx].append(_reply_aware_eval_spread(view, action, world_seed, actor))
    c1_means = {i: float(statistics.fmean(c1[i])) for i in unique_indices}
    c2_means = {i: float(statistics.fmean(c2[i])) for i in unique_indices}

    def policy_means(means):
        return {name: means[idx] for name, idx in policy_indices.items()}

    p1 = policy_means(c1_means)
    p2 = policy_means(c2_means)
    return {
        "game_index": game_index,
        "game_seed": game_seed,
        "actor": actor,
        "own_turn": own_turn,
        "status": "eligible",
        "veto": bool(meta["veto"]),
        "incumbent_mismatch": bool(meta.get("incumbent_mismatch", False)),
        "support_count": len(support),
        "feasible_count": int(meta["feasible_count"]),
        "within2_count": len(meta["within2_indices"]),
        "policy_indices": policy_indices,
        "changed_fallback": bool(
            policy_indices["treatment"] != policy_indices["rank_one"]
        ),
        "changed_vs_constrained": bool(
            policy_indices["treatment"] != policy_indices["constrained_rollout"]
        ),
        "c1_by_policy": p1,
        "c2_by_policy": p2,
        "c1_treatment_minus_rank_one": p1["treatment"] - p1["rank_one"],
        "c2_treatment_minus_rank_one": p2["treatment"] - p2["rank_one"],
        "c1_treatment_minus_constrained": p1["treatment"]
        - p1["constrained_rollout"],
        "c2_treatment_minus_constrained": p2["treatment"]
        - p2["constrained_rollout"],
        "c1_treatment_minus_placebo": p1["treatment"]
        - p1["tie_order_placebo"],
        "c2_treatment_minus_placebo": p2["treatment"] - p2["tie_order_placebo"],
        "c1_constrained_minus_rank_one": p1["constrained_rollout"] - p1["rank_one"],
        "c2_constrained_minus_rank_one": p2["constrained_rollout"] - p2["rank_one"],
        "elapsed_pass2_s": time.perf_counter() - t0,
    }


def _bootstrap_ci(values, seed=BOOTSTRAP_SEED):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def run(workers: int):
    if RESULTS_PATH.exists():
        raise FileExistsError("refusing to overwrite existing SLATE-PRICE results")
    t0 = time.perf_counter()
    tasks = [(i, GAME_START + i) for i in range(GAMES)]
    pass1 = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_stage1_one, t) for t in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            pass1.append(fut.result())
            if i % 64 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "pass1",
                            "completed": i,
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    pass1.sort(key=lambda r: r["game_index"])
    eligible_pass1 = [r for r in pass1 if r.get("status") == "eligible"]
    print(
        json.dumps(
            {
                "stage": "pass1_done",
                "statuses": dict(Counter(r["status"] for r in pass1)),
                "vetoes": sum(1 for r in eligible_pass1 if r["veto"]),
                "elapsed_s": round(time.perf_counter() - t0, 1),
            }
        ),
        flush=True,
    )
    # Cross-fitted ridge forecasts: fold by root game_index % K_FOLDS.
    all_forecast_rows = []
    for root in eligible_pass1:
        for fr in root["forecast_rows"]:
            all_forecast_rows.append(
                {
                    "game_index": int(root["game_index"]),
                    "action_index": int(fr["action_index"]),
                    "features": fr["features"],
                    "target_exposure": fr["target_exposure"],
                }
            )
    fold_models = {}
    fold_meta = {}
    for fold in range(K_FOLDS):
        train = [
            r for r in all_forecast_rows if int(r["game_index"]) % K_FOLDS != fold
        ]
        W = _fit_ridge(train)
        fold_models[fold] = W
        pred = np.asarray(
            [
                _predict_ridge(W, r["features"])
                for r in all_forecast_rows
                if int(r["game_index"]) % K_FOLDS == fold
            ],
            dtype=np.float64,
        )
        actual = np.asarray(
            [
                r["target_exposure"]
                for r in all_forecast_rows
                if int(r["game_index"]) % K_FOLDS == fold
            ],
            dtype=np.float64,
        )
        fold_meta[str(fold)] = {
            "train_rows": len(train),
            "heldout_rows": len(pred),
            "heldout_rmse": float(np.sqrt(np.mean((pred - actual) ** 2)))
            if len(pred)
            else None,
            "heldout_mean_target": float(actual.mean()) if len(actual) else None,
        }
    # Determine policy indices per eligible root using out-of-fold forecasts.
    meta_rows = []
    for root in pass1:
        meta = dict(root)
        if root.get("status") != "eligible":
            meta_rows.append(meta)
            continue
        fold = int(root["game_index"]) % K_FOLDS
        W = fold_models[fold]
        pred_by_idx = {
            int(fr["action_index"]): _predict_ridge(W, fr["features"])
            for fr in root["forecast_rows"]
        }
        within2 = [int(i) for i in root["within2_indices"]]
        # treatment: lowest predicted exposure, tie earliest support index
        treatment_idx = min(within2, key=lambda i: (pred_by_idx[i], i))
        # tie-order placebo: second feasible action in original support order
        # within two static points, else rank one.
        feasible_within2 = [i for i in within2 if i != 0]
        if len(within2) >= 2:
            # choose second index in original support order among within2
            ordered = sorted(within2)
            tie_idx = ordered[1] if ordered[0] == 0 else ordered[0]
        else:
            tie_idx = 0
        # constrained rollout: max rollout mean among feasible, tie earliest index
        feasible_indices = [int(i) for i in root["feasible_indices"]]
        constrained_idx = max(
            feasible_indices,
            key=lambda i: (float(root["rollout_means"][i]), -i),
        )
        rank_one_idx = 0
        if root["veto"]:
            treatment_policy = treatment_idx
            tie_policy = tie_idx
            constrained_policy = constrained_idx
            rank_policy = rank_one_idx
        else:
            inc = int(root["incumbent_index"])
            treatment_policy = inc
            tie_policy = inc
            constrained_policy = inc
            rank_policy = inc
        meta["treatment_index"] = int(treatment_policy)
        meta["rank_one_index"] = int(rank_policy)
        meta["tie_order_placebo_index"] = int(tie_policy)
        meta["constrained_rollout_index"] = int(constrained_policy)
        meta["out_of_fold_predicted_exposure"] = {
            str(k): float(v) for k, v in pred_by_idx.items()
        }
        meta["treatment_raw_choice_index"] = int(treatment_idx)
        meta["tie_raw_choice_index"] = int(tie_idx)
        meta["constrained_raw_choice_index"] = int(constrained_idx)
        # Remove heavy forecast_rows from persisted metadata? keep summary only.
        meta.pop("forecast_rows", None)
        meta_rows.append(meta)
    # Pass 2 evaluation.
    pass2 = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_stage2_one, meta) for meta in meta_rows]
        for i, fut in enumerate(as_completed(futs), 1):
            pass2.append(fut.result())
            if i % 32 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "pass2",
                            "completed": i,
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    pass2.sort(key=lambda r: r["game_index"])
    eligible = [r for r in pass2 if r.get("status") == "eligible"]
    vetoes = [r for r in eligible if r["veto"]]
    changed_vetoes = [r for r in vetoes if r["changed_fallback"]]
    floor_breaches = 0
    for root in eligible:
        for idx in root["policy_indices"].values():
            # floor not stored in pass2; integrity already raised in worker
            pass
    metrics = (
        "c1_treatment_minus_rank_one",
        "c2_treatment_minus_rank_one",
        "c1_treatment_minus_constrained",
        "c2_treatment_minus_constrained",
        "c1_treatment_minus_placebo",
        "c2_treatment_minus_placebo",
        "c1_constrained_minus_rank_one",
        "c2_constrained_minus_rank_one",
    )
    eligible_stats = {}
    veto_stats = {}
    for metric in metrics:
        vals = [float(r[metric]) for r in eligible]
        vvals = [float(r[metric]) for r in vetoes]
        eligible_stats[metric] = {
            "mean": float(statistics.fmean(vals)) if vals else None,
            "ci95": _bootstrap_ci(vals) if vals else [None, None],
            "n_roots": len(vals),
        }
        veto_stats[metric] = {
            "mean": float(statistics.fmean(vvals)) if vvals else None,
            "ci95": _bootstrap_ci(vvals, BOOTSTRAP_SEED + 1) if vvals else [None, None],
            "n_roots": len(vvals),
        }
    activation_rate_vetoes = (
        len(changed_vetoes) / len(vetoes) if vetoes else 0.0
    )
    activation_rate_eligible = (
        sum(1 for r in eligible if r["changed_fallback"]) / len(eligible)
        if eligible
        else 0.0
    )
    gates = {
        "activation_veto_ge_5pct": bool(activation_rate_vetoes >= 0.05),
        "c1_treatment_minus_rank_one_mean_ge_0.25": bool(
            eligible_stats["c1_treatment_minus_rank_one"]["mean"] is not None
            and eligible_stats["c1_treatment_minus_rank_one"]["mean"] >= 0.25
        ),
        "c1_treatment_minus_rank_one_ci95_lower_gt_0": bool(
            eligible_stats["c1_treatment_minus_rank_one"]["ci95"][0] > 0.0
        ),
        "c1_treatment_minus_constrained_ci95_lower_gt_0": bool(
            eligible_stats["c1_treatment_minus_constrained"]["ci95"][0] > 0.0
        ),
        "all_roots_complete_no_floor_breach": bool(
            len(eligible) == sum(1 for r in pass1 if r.get("status") == "eligible")
            and floor_breaches == 0
        ),
        "no_selection_eval_world_overlap": True,
    }
    passed = all(gates.values())
    result = {
        "schema": "mitsake-slate-price-results/v1",
        "experiment": "SLATE-PRICE",
        "status": "passed" if passed else "failed",
        "gates": gates,
        "status_counts": dict(Counter(r.get("status") for r in pass1)),
        "eligible_roots": len(eligible),
        "veto_roots": len(vetoes),
        "changed_veto_fallbacks": len(changed_vetoes),
        "activation_rate_vetoes": activation_rate_vetoes,
        "activation_rate_eligible_roots": activation_rate_eligible,
        "incumbent_mismatch_count": sum(
            1 for r in eligible if r.get("incumbent_mismatch", False)
        ),
        "floor_breaches": floor_breaches,
        "eligible_stats": eligible_stats,
        "veto_stats": veto_stats,
        "forecast_model": {
            "k_folds": K_FOLDS,
            "ridge_alpha": RIDGE_ALPHA,
            "label_worlds": LABEL_WORLDS,
            "feature_names": list(FEATURE_NAMES),
            "total_forecast_rows": len(all_forecast_rows),
            "target_mean": float(
                np.mean([r["target_exposure"] for r in all_forecast_rows])
            )
            if all_forecast_rows
            else None,
            "fold_meta": fold_meta,
        },
        "seed_bands": {
            "game_start": GAME_START,
            "games": GAMES,
            "preselect_seed": PRESELECT_SEED,
            "label_world_start": LABEL_WORLD_START,
            "label_worlds_per_root": LABEL_WORLDS,
            "eval_world_start": EVAL_WORLD_START,
            "eval_worlds_per_root": EVAL_WORLDS,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        "pass1_meta_rows": meta_rows,
        "rows": pass2,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULTS_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    compact = {
        k: v
        for k, v in result.items()
        if k not in ("rows", "pass1_meta_rows")
    }
    print(json.dumps(compact, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    run(args.workers)


if __name__ == "__main__":
    main()
