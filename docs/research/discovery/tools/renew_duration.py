"""RENEW weak-keep duration diagnostic (default-off, planning only).

Stages: predict (independent predictor games), census (512 natural games),
evaluate (only if census pair incidence >= 10%).
"""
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
from scrabble_engine.evaluate import equity, leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
PREDICTOR_PATH = DISCOVERY / "RENEW_DURATION_PREDICTOR_2026-12-28.json"
CENSUS_PATH = DISCOVERY / "RENEW_DURATION_CENSUS_2026-12-28.json"
RESULTS_PATH = DISCOVERY / "RENEW_DURATION_RESULTS_2026-12-28.json"

PREDICTOR_GAME_START = 9141000001
PREDICTOR_GAMES = 512
CENSUS_GAME_START = 9140000001
CENSUS_GAMES = 512
PRESELECT_SEED = 9140009001
EVAL_WORLD_START = 9140200001
EVAL_WORLDS = 16
BOOTSTRAP_SEED = 9140999001
PAIR_MIN_GAMES = 52
DURATION_PROB_DIFF_MIN = 0.001
WITHIN_EQUITY_POINTS = 3.0
L2_REG = 1.0
PREFIX_MAX_PLIES = 200
LETTERS_27 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"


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


def _rack_tokens(rack) -> list[str]:
    return ["?" if tile.is_blank else str(tile.letter).upper() for tile in rack]


def _leave_tokens(view, move) -> list[str]:
    if move.kind == "play":
        return remaining_letters(view.rack, move.placements)
    return _rack_tokens(view.rack)


def _feature_vector(view, leave_tokens) -> list[float]:
    counts = Counter(leave_tokens)
    features = [float(counts.get(letter, 0)) / 7.0 for letter in LETTERS_27]
    features.extend(
        [
            float(view.bag_count) / 50.0,
            float(view.board.tile_count()) / 100.0,
            float(view.scores[view.player] - view.scores[1 - view.player]) / 50.0,
        ]
    )
    return features


def _fit_logistic(X, y, l2=L2_REG):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, d = X.shape
    Xa = np.concatenate((np.ones((n, 1)), X), axis=1)
    w = np.zeros(d + 1, dtype=np.float64)
    pen = np.zeros(d + 1, dtype=np.float64)
    pen[1:] = l2 / n

    def loss_grad(cur):
        z = Xa @ cur
        # stable log-loss
        loss = float(np.mean(np.logaddexp(0.0, z) - y * z))
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -50.0, 50.0)))
        grad = Xa.T @ (p - y) / n + pen * cur
        return loss + 0.5 * float(np.sum(pen * cur * cur)), p, grad

    loss, p_state, grad = loss_grad(w)
    for _ in range(50):
        if float(np.max(np.abs(grad))) < 1e-9:
            break
        weights = p_state * (1.0 - p_state)
        H = (Xa.T * weights) @ Xa / n + np.diag(pen)
        try:
            step = np.linalg.solve(H, grad)
        except np.linalg.LinAlgError:
            break
        direction = -step
        slope = float(grad @ direction)
        if not np.isfinite(slope) or slope >= 0.0:
            break
        alpha = 1.0
        accepted = False
        for _ in range(40):
            trial = w + alpha * direction
            trial_loss, trial_p, trial_grad = loss_grad(trial)
            if np.isfinite(trial_loss) and trial_loss <= loss + 1e-4 * alpha * slope:
                w, loss, p_state, grad = trial, trial_loss, trial_p, trial_grad
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            break
    if not np.isfinite(w).all() or float(np.max(np.abs(grad))) > 1e-4:
        raise RuntimeError("RENEW logistic fit did not converge")
    return w, loss


def _predict_logistic(w, features):
    x = np.concatenate(([1.0], np.asarray(features, dtype=np.float64)))
    z = float(w @ x)
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-min(z, 50.0)))
    ez = math.exp(max(z, -50.0))
    return ez / (1.0 + ez)


def _predictor_game_one(seed: int):
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    sequences = {0: [], 1: []}
    plies = 0
    while not game.over:
        view = game.public_view()
        player = int(view.player)
        max_score = int(
            native_max_play_score(view.board, view.rack, view.lexicon).max_score
        )
        move = static_equity_continuation(game)
        leave = _leave_tokens(view, move)
        entry = {
            "max_score": max_score,
            "bag_count": int(view.bag_count),
            "features": _feature_vector(view, leave),
        }
        sequences[player].append(entry)
        game.apply(move)
        plies += 1
        if plies > 180:
            raise RuntimeError("predictor game exceeded 180 plies")
    rows = []
    for player in (0, 1):
        seq = sequences[player]
        for k in range(len(seq) - 2):
            next1 = int(seq[k + 1]["max_score"])
            next2 = int(seq[k + 2]["max_score"])
            rows.append(
                {
                    "game_seed": int(seed),
                    "player": player,
                    "own_turn_index": k,
                    "features": seq[k]["features"],
                    "next1": next1,
                    "next2": next2,
                    "label_one": 1.0 if next1 < 20 else 0.0,
                    "label_two": 1.0 if (next1 < 20 and next2 < 20) else 0.0,
                }
            )
    return rows


def run_predict(workers: int):
    if PREDICTOR_PATH.exists():
        raise FileExistsError("refusing to overwrite RENEW predictor")
    t0 = time.perf_counter()
    rows = []
    tasks = [PREDICTOR_GAME_START + i for i in range(PREDICTOR_GAMES)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_predictor_game_one, s) for s in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.extend(fut.result())
            if i % 128 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "predict",
                            "games": i,
                            "rows": len(rows),
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    X = [r["features"] for r in rows]
    y1 = [r["label_one"] for r in rows]
    y2 = [r["label_two"] for r in rows]
    w_one, loss_one = _fit_logistic(X, y1)
    w_two, loss_two = _fit_logistic(X, y2)
    p1 = [_predict_logistic(w_one, x) for x in X]
    p2 = [_predict_logistic(w_two, x) for x in X]
    def metrics(pred, y):
        arr = np.asarray(pred)
        yy = np.asarray(y)
        brier = float(np.mean((arr - yy) ** 2))
        return {
            "mean_pred": float(arr.mean()),
            "label_rate": float(yy.mean()),
            "brier": brier,
            "accuracy": float(np.mean((arr >= 0.5) == (yy >= 0.5))),
        }

    payload = {
        "schema": "mitsake-renew-predictor/v1",
        "experiment": "RENEW",
        "features": ["count_" + ch for ch in LETTERS_27]
        + ["bag_count/50", "board_tiles/100", "margin/50"],
        "l2": L2_REG,
        "one_step_weights": [float(v) for v in w_one],
        "two_step_weights": [float(v) for v in w_two],
        "training": {
            "games": PREDICTOR_GAMES,
            "rows": len(rows),
            "one_step_loss": loss_one,
            "two_step_loss": loss_two,
            "one_step_metrics": metrics(p1, y1),
            "two_step_metrics": metrics(p2, y2),
            "seed_start": PREDICTOR_GAME_START,
            "seed_last": PREDICTOR_GAME_START + PREDICTOR_GAMES - 1,
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        },
    }
    PREDICTOR_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2), flush=True)


def _load_predictor():
    data = json.loads(PREDICTOR_PATH.read_text(encoding="utf-8"))
    return np.asarray(data["one_step_weights"], dtype=np.float64), np.asarray(
        data["two_step_weights"], dtype=np.float64
    )


def _preselect(game_index: int):
    rng = random.Random(PRESELECT_SEED + game_index)
    return rng.randrange(2), rng.randint(2, 7)


def _replay_to_root(game_seed: int, actor: int, own_turn: int):
    lex = _lexicon()
    game = Game.new(lex, seed=game_seed)
    agents = [_champion(game_seed * 10), _champion(game_seed * 10 + 1)]
    own_count = 0
    plies = 0
    while not game.over:
        if game.turn == actor:
            own_count += 1
            if own_count == own_turn:
                return game.public_view(), plies
        view = game.public_view()
        move = agents[game.turn].choose(view)
        game.apply(move)
        plies += 1
        if plies > PREFIX_MAX_PLIES:
            raise RuntimeError("RENEW replay exceeded prefix bound")
    return None, plies


def _census_one(task):
    game_index, game_seed = task
    actor, own_turn = _preselect(game_index)
    t0 = time.perf_counter()
    view, plies = _replay_to_root(game_seed, actor, own_turn)
    row = {
        "game_index": int(game_index),
        "game_seed": int(game_seed),
        "actor": int(actor),
        "own_turn": int(own_turn),
        "plies": int(plies),
    }
    if view is None:
        row["status"] = "unreached"
        row["elapsed_s"] = time.perf_counter() - t0
        return row
    if int(view.bag_count) < 25:
        row["status"] = "bag_lt25"
        row["elapsed_s"] = time.perf_counter() - t0
        return row
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    support = [m for m in support if m.kind == "play"]
    if not support:
        row["status"] = "no_support"
        row["elapsed_s"] = time.perf_counter() - t0
        return row
    floor = int(support[0].score)
    feasible_idx = [i for i, m in enumerate(support) if int(m.score) >= floor]
    w_one, w_two = _load_predictor()
    actions = []
    for i in feasible_idx:
        move = support[i]
        leave = _leave_tokens(view, move)
        feats = _feature_vector(view, leave)
        p_one = _predict_logistic(w_one, feats)
        p_two = _predict_logistic(w_two, feats)
        eq = float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name))
        lv = float(leave_value(leave, lexicon_name=view.lexicon.name))
        actions.append(
            {
                "index": int(i),
                "score": int(move.score),
                "equity": eq,
                "leave_klv": lv,
                "placements": len(move.placements),
                "p_one": float(p_one),
                "p_two": float(p_two),
                "leave_counts": {
                    ch: int(sum(1 for token in leave if token == ch))
                    for ch in sorted(set(leave))
                },
            }
        )
    qualifying = []
    for ai in range(len(actions)):
        for bi in range(ai + 1, len(actions)):
            a, b = actions[ai], actions[bi]
            eq_gap = abs(a["equity"] - b["equity"])
            p_gap = abs(a["p_two"] - b["p_two"])
            if eq_gap > WITHIN_EQUITY_POINTS + 1e-9:
                continue
            if p_gap < DURATION_PROB_DIFF_MIN:
                continue
            qualifying.append((p_gap, eq_gap, a, b))
    if qualifying:
        qualifying.sort(
            key=lambda item: (
                -item[0],
                item[1],
                abs(item[2]["placements"] - item[3]["placements"]),
                item[2]["index"],
                item[3]["index"],
            )
        )
        p_gap, eq_gap, a, b = qualifying[0]
        if a["p_two"] >= b["p_two"]:
            high, low = a, b
        else:
            high, low = b, a
        row.update(
            {
                "status": "eligible",
                "bag_count": int(view.bag_count),
                "support_count": len(support),
                "feasible_count": len(feasible_idx),
                "qualifying_pair_count": len(qualifying),
                "has_pair": True,
                "high_index": int(high["index"]),
                "low_index": int(low["index"]),
                "high_p_two": float(high["p_two"]),
                "low_p_two": float(low["p_two"]),
                "delta_p_two": float(high["p_two"] - low["p_two"]),
                "high_p_one": float(high["p_one"]),
                "low_p_one": float(low["p_one"]),
                "delta_p_one": float(high["p_one"] - low["p_one"]),
                "high_equity": float(high["equity"]),
                "low_equity": float(low["equity"]),
                "delta_equity": float(high["equity"] - low["equity"]),
                "high_placements": int(high["placements"]),
                "low_placements": int(low["placements"]),
                "delta_placements": int(high["placements"] - low["placements"]),
                "high_leave_klv": float(high["leave_klv"]),
                "low_leave_klv": float(low["leave_klv"]),
                "actions": actions,
            }
        )
    else:
        row.update(
            {
                "status": "eligible",
                "bag_count": int(view.bag_count),
                "support_count": len(support),
                "feasible_count": len(feasible_idx),
                "qualifying_pair_count": 0,
                "has_pair": False,
                "actions": actions,
            }
        )
    row["elapsed_s"] = time.perf_counter() - t0
    return row


def run_census(workers: int):
    if CENSUS_PATH.exists():
        raise FileExistsError("refusing to overwrite RENEW census")
    if not PREDICTOR_PATH.exists():
        raise FileNotFoundError("RENEW predictor missing")
    t0 = time.perf_counter()
    tasks = [(i, CENSUS_GAME_START + i) for i in range(CENSUS_GAMES)]
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_census_one, t) for t in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.append(fut.result())
            if i % 128 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "census",
                            "completed": i,
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    rows.sort(key=lambda r: r["game_index"])
    status_counts = Counter(r["status"] for r in rows)
    eligible = [r for r in rows if r["status"] == "eligible"]
    pairs = [r for r in eligible if r.get("has_pair")]
    baseline = [r for r in eligible if not r.get("has_pair")]
    summary = {
        "games": len(rows),
        "status_counts": dict(status_counts),
        "eligible_roots": len(eligible),
        "pair_roots": len(pairs),
        "pair_rate_all_games": len(pairs) / len(rows),
        "pair_rate_eligible": len(pairs) / len(eligible) if eligible else None,
        "pair_min_games": PAIR_MIN_GAMES,
        "census_trigger_passed": len(pairs) >= PAIR_MIN_GAMES,
        "collapsed_eligible_no_pair": len(baseline),
        "mean_delta_p_two": float(statistics.fmean(r["delta_p_two"] for r in pairs))
        if pairs
        else None,
        "median_delta_p_two": float(statistics.median(r["delta_p_two"] for r in pairs))
        if pairs
        else None,
        "mean_abs_delta_equity": float(
            statistics.fmean(abs(r["delta_equity"]) for r in pairs)
        )
        if pairs
        else None,
        "mean_abs_delta_placements": float(
            statistics.fmean(abs(r["delta_placements"]) for r in pairs)
        )
        if pairs
        else None,
        "exact_matched_pair_count": sum(
            1
            for r in pairs
            if abs(r["delta_equity"]) <= 1.0 and r["delta_placements"] == 0
        ),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    payload = {
        "schema": "mitsake-renew-census/v1",
        "experiment": "RENEW",
        "predictor_file": str(PREDICTOR_PATH.relative_to(ROOT)).replace("\\", "/"),
        "seed_bands": {
            "census_game_start": CENSUS_GAME_START,
            "census_games": CENSUS_GAMES,
            "preselect_seed": PRESELECT_SEED,
            "eval_world_start": EVAL_WORLD_START,
            "eval_worlds": EVAL_WORLDS,
        },
        "summary": summary,
        "rows": rows,
    }
    CENSUS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _klv(tokens, lex):
    return float(leave_value(tokens, lexicon_name=lex.name))


def _simulate_policy_branch(view, root_move, world_seed: int, policy: str, actor: int):
    lex = view.lexicon
    game = make_public_world(view, world_seed)
    if policy == "reply_aware_guard1":
        agents = [
            _reply_aware_agent(world_seed * 100 + 0),
            _reply_aware_agent(world_seed * 100 + 1),
        ]
    else:
        agents = None
    root_leave = _leave_tokens(view, root_move)
    L1 = _klv(root_leave, lex)
    before = list(game.scores)
    game.apply(root_move)
    own_root = float(game.scores[actor] - before[actor])
    net_pairs = [0.0, 0.0, 0.0]
    net_pairs[0] += float(
        (game.scores[actor] - before[actor]) - (game.scores[1 - actor] - before[1 - actor])
    )
    L_after = [None, L1, None, None]
    telescoping_flags = []
    for pair in range(1, 4):
        if pair > 1:
            if game.over:
                break
            current = game.public_view()
            if policy == "static_equity":
                move = static_equity_continuation(game)
            else:
                move = agents[int(current.player)].choose(current)
            leave = _leave_tokens(current, move)
            L_after[pair] = _klv(leave, lex)
            before = list(game.scores)
            game.apply(move)
            net_pairs[pair - 1] += float(
                (game.scores[actor] - before[actor])
                - (game.scores[1 - actor] - before[1 - actor])
            )
        if game.over:
            break
        current = game.public_view()
        if policy == "static_equity":
            move = static_equity_continuation(game)
        else:
            move = agents[int(current.player)].choose(current)
        before = list(game.scores)
        game.apply(move)
        net_pairs[pair - 1] += float(
            (game.scores[actor] - before[actor])
            - (game.scores[1 - actor] - before[1 - actor])
        )
    complete_three_pairs = (not game.over) and len(game.history) >= 7
    # final own leave potential is zero if game ended before/at horizon;
    # otherwise KLV of the leave after own round-3 play.
    final_leave = (
        float(L_after[3])
        if (not game.over and L_after[3] is not None)
        else 0.0
    )
    residual_r23 = net_pairs[1] + net_pairs[2] + (final_leave - L1)
    net_scoring = net_pairs[0] + net_pairs[1] + net_pairs[2]
    residual_full = net_scoring - own_root - L1 + final_leave
    if (
        L_after[2] is not None
        and L_after[3] is not None
        and not game.over
    ):
        round_rewards_r23 = net_pairs[1] + net_pairs[2]
        leave_changes = (float(L_after[2]) - L1) + (
            float(L_after[3]) - float(L_after[2])
        )
        telescoping_flags.append(
            abs((round_rewards_r23 + leave_changes) - residual_r23) <= 1e-9
        )
    return {
        "residual_r23": float(residual_r23),
        "residual_full": float(residual_full),
        "game_over": bool(game.over),
        "complete_three_pairs": bool(complete_three_pairs),
        "root_leave_klv": float(L1),
        "final_leave_klv": float(final_leave),
        "net_pairs": [float(v) for v in net_pairs],
        "telescoping_ok": all(telescoping_flags) if telescoping_flags else None,
    }


def _eval_one(task):
    row = task
    game_index = int(row["game_index"])
    actor = int(row["actor"])
    own_turn = int(row["own_turn"])
    game_seed = int(row["game_seed"])
    t0 = time.perf_counter()
    view, _plies = _replay_to_root(game_seed, actor, own_turn)
    if view is None:
        raise RuntimeError(f"RENEW target root unreachable seed={game_seed}")
    support = [
        m
        for m in native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
        if m.kind == "play"
    ]
    high_move = support[int(row["high_index"])]
    low_move = support[int(row["low_index"])]
    if int(high_move.score) < int(support[0].score) or int(low_move.score) < int(
        support[0].score
    ):
        raise RuntimeError("RENEW target action violates guard floor")
    out = {
        "game_index": game_index,
        "game_seed": game_seed,
        "actor": actor,
        "own_turn": own_turn,
        "high_index": int(row["high_index"]),
        "low_index": int(row["low_index"]),
        "delta_p_two": float(row["delta_p_two"]),
        "delta_p_one": float(row["delta_p_one"]),
        "delta_equity": float(row["delta_equity"]),
        "delta_placements": int(row["delta_placements"]),
        "exact_matched": bool(
            abs(float(row["delta_equity"])) <= 1.0
            and int(row["delta_placements"]) == 0
        ),
        "policies": {},
    }
    for policy in ("static_equity", "reply_aware_guard1"):
        residuals = {"high": [], "low": []}
        telescoping = []
        terminal_ends = 0
        for w in range(EVAL_WORLDS):
            world_seed = EVAL_WORLD_START + game_index * EVAL_WORLDS + w
            for label, move in (("high", high_move), ("low", low_move)):
                branch = _simulate_policy_branch(
                    view, move, world_seed, policy, actor
                )
                residuals[label].append(branch["residual_r23"])
                if branch["telescoping_ok"] is not None:
                    telescoping.append(bool(branch["telescoping_ok"]))
                if branch["game_over"]:
                    terminal_ends += 1
        high_mean = float(statistics.fmean(residuals["high"]))
        low_mean = float(statistics.fmean(residuals["low"]))
        out["policies"][policy] = {
            "high_residual_mean": high_mean,
            "low_residual_mean": low_mean,
            "gap_low_minus_high": low_mean - high_mean,
            "telescoping_checks": len(telescoping),
            "telescoping_all_ok": all(telescoping) if telescoping else None,
            "terminal_branch_ends": terminal_ends,
        }
    out["elapsed_s"] = time.perf_counter() - t0
    return out


def _bootstrap_mean_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"mean": float(arr.mean()), "ci95": [float(lo), float(hi)], "n": len(arr)}


def _ols_bootstrap_ci(rows, gap_key, seed):
    # gap ~ intercept + delta_p_two + delta_p_one + delta_equity + delta_placements
    X = np.asarray(
        [
            [
                1.0,
                float(r["delta_p_two"]),
                float(r["delta_p_one"]),
                float(r["delta_equity"]),
                float(r["delta_placements"]),
            ]
            for r in rows
        ],
        dtype=np.float64,
    )
    y = np.asarray([float(r["policies"][gap_key[0]][gap_key[1]]) for r in rows], dtype=np.float64)
    XtX = X.T @ X
    beta = np.linalg.lstsq(XtX, X.T @ y, rcond=None)[0]
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(20000):
        idx = rng.integers(0, len(y), size=len(y))
        Xb = X[idx]
        yb = y[idx]
        try:
            b = np.linalg.lstsq(Xb.T @ Xb, Xb.T @ yb, rcond=None)[0]
        except np.linalg.LinAlgError:
            continue
        draws.append(float(b[1]))
    # point beta and bootstrap distribution of coefficient delta_p_two
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "feature_order": [
            "intercept",
            "delta_p_two",
            "delta_p_one",
            "delta_equity",
            "delta_placements",
        ],
        "beta": [float(v) for v in beta],
        "delta_p_two_ci95": [float(lo), float(hi)],
        "delta_p_one_beta": float(beta[2]),
    }


def run_evaluate(workers: int):
    if RESULTS_PATH.exists():
        raise FileExistsError("refusing to overwrite RENEW results")
    census = json.loads(CENSUS_PATH.read_text(encoding="utf-8"))
    if not census["summary"].get("census_trigger_passed"):
        result = {
            "schema": "mitsake-renew-results/v1",
            "experiment": "RENEW",
            "status": "failed_census_opportunity",
            "census_summary": census["summary"],
            "gates": {"census_pairs_ge_10pct": False},
            "rows": [],
        }
        RESULTS_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    targets = [r for r in census["rows"] if r.get("has_pair")]
    t0 = time.perf_counter()
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_eval_one, r) for r in targets]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.append(fut.result())
            if i % 32 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "evaluate",
                            "completed": i,
                            "targets": len(targets),
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    rows.sort(key=lambda r: r["game_index"])
    policies = ("static_equity", "reply_aware_guard1")
    primary_stats = {}
    ols_stats = {}
    exact_subset = [r for r in rows if r["exact_matched"]]
    for pi, policy in enumerate(policies):
        gaps = [float(r["policies"][policy]["gap_low_minus_high"]) for r in rows]
        primary_stats[policy] = _bootstrap_mean_ci(gaps, BOOTSTRAP_SEED + pi)
        ols_stats[policy] = _ols_bootstrap_ci(
            rows, (policy, "gap_low_minus_high"), BOOTSTRAP_SEED + 10 + pi
        )
        if exact_subset:
            exact_gaps = [
                float(r["policies"][policy]["gap_low_minus_high"])
                for r in exact_subset
            ]
            primary_stats[policy]["exact_matched_mean"] = float(
                statistics.fmean(exact_gaps)
            )
            primary_stats[policy]["exact_matched_n"] = len(exact_gaps)
    gates = {
        "census_pairs_ge_10pct": bool(
            census["summary"]["pair_roots"] >= PAIR_MIN_GAMES
        ),
        "static_equity_gap_ge_1": bool(
            primary_stats["static_equity"]["mean"] >= 1.0
        ),
        "static_equity_ci_lower_gt_0": bool(
            primary_stats["static_equity"]["ci95"][0] > 0.0
        ),
        "reply_aware_guard1_gap_ge_1": bool(
            primary_stats["reply_aware_guard1"]["mean"] >= 1.0
        ),
        "reply_aware_guard1_ci_lower_gt_0": bool(
            primary_stats["reply_aware_guard1"]["ci95"][0] > 0.0
        ),
        "static_equity_beyond_one_step_coeff_lower_gt_0": bool(
            ols_stats["static_equity"]["delta_p_two_ci95"][0] > 0.0
        ),
        "reply_aware_guard1_beyond_one_step_coeff_lower_gt_0": bool(
            ols_stats["reply_aware_guard1"]["delta_p_two_ci95"][0] > 0.0
        ),
        "all_targeted_complete": bool(len(rows) == len(targets)),
    }
    passed = all(gates.values())
    result = {
        "schema": "mitsake-renew-results/v1",
        "experiment": "RENEW",
        "status": "passed" if passed else "failed",
        "gates": gates,
        "census_summary": census["summary"],
        "targeted_roots": len(rows),
        "exact_matched_roots": len(exact_subset),
        "primary_paired_gap_low_minus_high": primary_stats,
        "beyond_one_step_ols": ols_stats,
        "seed_bands": {
            "predictor_game_start": PREDICTOR_GAME_START,
            "predictor_games": PREDICTOR_GAMES,
            "census_game_start": CENSUS_GAME_START,
            "census_games": CENSUS_GAMES,
            "preselect_seed": PRESELECT_SEED,
            "eval_world_start": EVAL_WORLD_START,
            "eval_worlds": EVAL_WORLDS,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULTS_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "rows"}, indent=2
        ),
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stage", choices=("predict", "census", "evaluate"), required=True
    )
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    if args.stage == "predict":
        run_predict(args.workers)
    elif args.stage == "census":
        run_census(args.workers)
    else:
        run_evaluate(args.workers)


if __name__ == "__main__":
    main()
