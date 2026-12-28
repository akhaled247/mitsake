"""RENEW-TURN finite-pool draw-slot supply interaction diagnostic (default-off)."""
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
from scrabble_engine.board import PREMIUMS  # noqa: E402
from scrabble_engine.evaluate import (  # noqa: E402
    TILE_LEAVE,
    equity,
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

DISCOVERY = ROOT / "docs" / "research" / "discovery"
PREDICTOR_PATH = DISCOVERY / "RENEW_DURATION_PREDICTOR_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "RENEW_TURN_TRAIN_2026-12-28.json"
RESULTS_PATH = DISCOVERY / "RENEW_TURN_RESULTS_2026-12-28.json"

TRAIN_GAME_START = 9160000001
TRAIN_GAMES = 4096
TRAIN_PRESELECT_START = 9169000001
HOLDOUT_GAME_START = 9161000001
HOLDOUT_GAMES = 4096
HOLDOUT_PRESELECT_START = 9169005001
TRAIN_WORLD_START = 9162000001
TRAIN_WORLDS = 8
EVAL_WORLD_START = 9166000001
EVAL_WORLDS = 16
SHUFFLE_TRAIN_SEED = 9169009001
SHUFFLE_HOLDOUT_SEED = 9169009002
BOOTSTRAP_SEED = 9169990001
LETTERS_27 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
CHUNK_GAMES = 32
MIN_PAIR_GAMES = 20
WITHIN_EQUITY = 3.0
MAX_P_ONE_DIFF = 0.10
MIN_EXTRA_TILES = 2

_RENEW_PREDICTOR = None
_TRIE_READY = False


def _lexicon():
    global _TRIE_READY
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if not _TRIE_READY:
        _ensure_trie(lex)
        ensure_rust_klv2(lex.name)
        _TRIE_READY = True
    return lex


def _one_step_weights():
    global _RENEW_PREDICTOR
    if _RENEW_PREDICTOR is None:
        data = json.loads(PREDICTOR_PATH.read_text(encoding="utf-8"))
        _RENEW_PREDICTOR = np.asarray(data["one_step_weights"], dtype=np.float64)
    return _RENEW_PREDICTOR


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


def _recovery_features(view, leave_tokens) -> list[float]:
    counts = Counter(leave_tokens)
    features = [float(counts.get(ch, 0)) / 7.0 for ch in LETTERS_27]
    features.extend(
        [
            float(view.bag_count) / 50.0,
            float(view.board.tile_count()) / 100.0,
            float(view.scores[view.player] - view.scores[1 - view.player]) / 50.0,
        ]
    )
    return features


def _predict_one_step(view, leave_tokens) -> float:
    w = _one_step_weights()
    x = np.concatenate(([1.0], np.asarray(_recovery_features(view, leave_tokens))))
    z = float(w @ x)
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-min(z, 50.0)))
    ez = math.exp(max(z, -50.0))
    return ez / (1.0 + ez)


def _supply_quality(view) -> float:
    total = sum(int(v) for v in view.unseen.values())
    if total <= 0:
        return 0.0
    value = 0.0
    for token, count in view.unseen.items():
        value += int(count) * float(TILE_LEAVE.get(str(token).upper(), 0.0))
    return value / float(total)


def _static_scores(view, action, world_seed, actor):
    game = make_public_world(view, world_seed)
    game.apply(action)
    scores = finish_terminal_world(game)
    return (
        float(int(scores[actor])),
        float(int(scores[1 - actor])),
        float(int(scores[actor]) - int(scores[1 - actor])),
    )


def _reply_scores(view, action, world_seed, actor):
    game = make_public_world(view, world_seed)
    game.apply(action)
    agents = [
        _reply_aware_agent(world_seed * 100 + 0),
        _reply_aware_agent(world_seed * 100 + 1),
    ]
    plies = len(game.history)
    while not game.over:
        cur = game.public_view()
        move = agents[int(cur.player)].choose(cur)
        game.apply(move)
        plies += 1
        if plies > 220:
            raise RuntimeError("RENEW-TURN reply-aware continuation exceeded plies")
    return (
        float(int(game.scores[actor])),
        float(int(game.scores[1 - actor])),
        float(int(game.scores[actor]) - int(game.scores[1 - actor])),
    )


def _preselect(game_index: int, base: int):
    rng = random.Random(base + game_index)
    return rng.randrange(2), rng.randint(4, 10)


def _root_from_game(game_seed: int, actor: int, own_turn: int):
    lex = _lexicon()
    game = Game.new(lex, seed=game_seed)
    own_count = 0
    plies = 0
    while not game.over:
        if game.turn == actor:
            own_count += 1
            if own_count == own_turn:
                view = game.public_view()
                if not (20 <= int(view.bag_count) <= 50):
                    return "bag_out_of_range", view, plies
                return "eligible", view, plies
        game.apply(static_equity_continuation(game))
        plies += 1
        if plies > 200:
            raise RuntimeError("RENEW-TURN prefix exceeded 200 plies")
    return "unreached", None, plies


def _pair_from_root(view):
    support = [
        m
        for m in native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
        if m.kind == "play"
    ]
    if not support:
        return None
    floor = int(support[0].score)
    feasible = [m for m in support if int(m.score) >= floor]
    if len(feasible) < 2:
        return None
    details = []
    for idx, move in enumerate(feasible):
        leave = _leave_tokens(view, move)
        eq = float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name))
        lv = float(leave_value(leave, lexicon_name=view.lexicon.name))
        p_one = _predict_one_step(view, leave)
        details.append(
            {
                "move": move,
                "placements": len(move.placements),
                "equity": eq,
                "klv": lv,
                "p_one": p_one,
            }
        )
    qualifying = []
    for i in range(len(details)):
        for j in range(i + 1, len(details)):
            a, b = details[i], details[j]
            d_extra = abs(a["placements"] - b["placements"])
            if d_extra < MIN_EXTRA_TILES:
                continue
            eq_gap = abs(a["equity"] - b["equity"])
            if eq_gap > WITHIN_EQUITY + 1e-9:
                continue
            p_gap = abs(a["p_one"] - b["p_one"])
            if p_gap > MAX_P_ONE_DIFF + 1e-9:
                continue
            qualifying.append((d_extra, eq_gap, p_gap, a, b))
    if not qualifying:
        return None
    qualifying.sort(
        key=lambda item: (
            -item[0],
            item[1],
            item[2],
            _move_key(item[3]["move"]),
            _move_key(item[4]["move"]),
        )
    )
    d_extra, eq_gap, p_gap, a, b = qualifying[0]
    if a["placements"] > b["placements"]:
        long_a, short_a = a, b
    elif b["placements"] > a["placements"]:
        long_a, short_a = b, a
    else:
        return None
    d_klv = long_a["klv"] - short_a["klv"]
    d_equity = long_a["equity"] - short_a["equity"]
    total_unseen = sum(int(v) for v in view.unseen.values())
    sq = _supply_quality(view)
    fpm = float(d_extra) * sq * (1.0 - float(d_extra) / float(total_unseen + 1))
    return {
        "long_move": long_a["move"],
        "short_move": short_a["move"],
        "long_index_in_support": support.index(long_a["move"]),
        "short_index_in_support": support.index(short_a["move"]),
        "support_count": len(support),
        "feasible_count": len(feasible),
        "qualifying_pair_count": len(qualifying),
        "d_extra": int(d_extra),
        "d_klv": float(d_klv),
        "d_equity": float(d_equity),
        "d_p_one": float(long_a["p_one"] - short_a["p_one"]),
        "supply_quality": float(sq),
        "total_unseen": int(total_unseen),
        "finite_pool_marginal": float(fpm),
        "long_leave_klv": float(long_a["klv"]),
        "short_leave_klv": float(short_a["klv"]),
        "long_placements": int(long_a["placements"]),
        "short_placements": int(short_a["placements"]),
        "long_score": int(long_a["move"].score),
        "short_score": int(short_a["move"].score),
    }


def _train_chunk(task):
    preselect_start, items = task
    rows = []
    for game_index, game_seed in items:
        actor, own_turn = _preselect(game_index, preselect_start)
        status, view, plies = _root_from_game(game_seed, actor, own_turn)
        row = {
            "game_index": int(game_index),
            "game_seed": int(game_seed),
            "actor": int(actor),
            "own_turn": int(own_turn),
            "status": status,
            "plies": int(plies),
        }
        if status != "eligible":
            rows.append(row)
            continue
        pair = _pair_from_root(view)
        if pair is None:
            row["status"] = "eligible_no_pair"
            rows.append(row)
            continue
        long_spreads = []
        short_spreads = []
        for w in range(TRAIN_WORLDS):
            world_seed = TRAIN_WORLD_START + game_index * TRAIN_WORLDS + w
            _, _, ls = _static_scores(view, pair["long_move"], world_seed, actor)
            _, _, ss = _static_scores(view, pair["short_move"], world_seed, actor)
            long_spreads.append(ls)
            short_spreads.append(ss)
        target = float(statistics.fmean(long_spreads) - statistics.fmean(short_spreads))
        row.update(
            {
                "status": "pair",
                **{
                    k: v
                    for k, v in pair.items()
                    if k not in ("long_move", "short_move")
                },
                "target_long_minus_short": target,
            }
        )
        rows.append(row)
    return rows


def _fit_ols(rows, columns):
    X = np.asarray(
        [[1.0] + [float(r[c]) for c in columns] for r in rows], dtype=np.float64
    )
    y = np.asarray([float(r["target_long_minus_short"]) for r in rows], dtype=np.float64)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    pred = X @ beta
    resid = y - pred
    return {
        "columns": ["intercept"] + list(columns),
        "beta": [float(v) for v in beta],
        "train_n": len(rows),
        "train_rmse": float(np.sqrt(np.mean(resid ** 2))),
        "train_mean_target": float(y.mean()),
    }


def run_train(workers: int):
    if TRAIN_PATH.exists():
        raise FileExistsError("refusing to overwrite RENEW-TURN train artifact")
    t0 = time.perf_counter()
    items = [(i, TRAIN_GAME_START + i) for i in range(TRAIN_GAMES)]
    chunks = [
        (TRAIN_PRESELECT_START, items[i : i + CHUNK_GAMES])
        for i in range(0, len(items), CHUNK_GAMES)
    ]
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_train_chunk, c) for c in chunks]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.extend(fut.result())
            if i % 16 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "train",
                            "chunks": i,
                            "games": len(rows),
                            "pairs": sum(1 for r in rows if r["status"] == "pair"),
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    rows.sort(key=lambda r: r["game_index"])
    pair_rows = [r for r in rows if r["status"] == "pair"]
    counts = Counter(r["status"] for r in rows)
    if len(pair_rows) < MIN_PAIR_GAMES:
        payload = {
            "schema": "mitsake-renew-turn-train/v1",
            "experiment": "RENEW-TURN",
            "status": "insufficient_training_pairs",
            "status_counts": dict(counts),
            "pair_roots": len(pair_rows),
            "min_pair_games": MIN_PAIR_GAMES,
            "rows": rows,
        }
        TRAIN_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in payload.items() if k != "rows"}, indent=2))
        return
    supply_values = sorted(float(r["supply_quality"]) for r in pair_rows)
    median_supply = float(
        np.median(np.asarray(supply_values, dtype=np.float64))
    )
    const_cols = ["d_extra", "d_klv", "d_equity"]
    cand_cols = ["d_extra", "finite_pool_marginal", "d_klv", "d_equity"]
    const_model = _fit_ols(pair_rows, const_cols)
    cand_model = _fit_ols(pair_rows, cand_cols)
    rng = np.random.default_rng(SHUFFLE_TRAIN_SEED)
    perm = rng.permutation(len(pair_rows))
    shuffled_rows = []
    for pos, row in enumerate(pair_rows):
        copy = dict(row)
        copy["finite_pool_marginal"] = float(
            pair_rows[int(perm[pos])]["finite_pool_marginal"]
        )
        shuffled_rows.append(copy)
    shuf_model = _fit_ols(shuffled_rows, cand_cols)
    payload = {
        "schema": "mitsake-renew-turn-train/v1",
        "experiment": "RENEW-TURN",
        "status": "frozen",
        "status_counts": dict(counts),
        "pair_roots": len(pair_rows),
        "pair_rate_all_train_games": len(pair_rows) / float(len(rows)),
        "min_pair_games": MIN_PAIR_GAMES,
        "median_supply_quality": median_supply,
        "constant_model": const_model,
        "finite_pool_model": cand_model,
        "shuffled_model": shuf_model,
        "seed_bands": {
            "train_game_start": TRAIN_GAME_START,
            "train_games": TRAIN_GAMES,
            "train_preselect_start": TRAIN_PRESELECT_START,
            "train_world_start": TRAIN_WORLD_START,
            "train_worlds": TRAIN_WORLDS,
            "shuffle_train_seed": SHUFFLE_TRAIN_SEED,
        },
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {k: v for k, v in payload.items() if k != "rows"}, indent=2
        ),
        flush=True,
    )


def _holdout_chunk(task):
    preselect_start, items = task
    rows = []
    for game_index, game_seed in items:
        actor, own_turn = _preselect(game_index, preselect_start)
        status, view, plies = _root_from_game(game_seed, actor, own_turn)
        row = {
            "game_index": int(game_index),
            "game_seed": int(game_seed),
            "actor": int(actor),
            "own_turn": int(own_turn),
            "status": status,
            "plies": int(plies),
        }
        if status != "eligible":
            rows.append(row)
            continue
        pair = _pair_from_root(view)
        if pair is None:
            row["status"] = "eligible_no_pair"
            rows.append(row)
            continue
        outcomes = {p: {"long": [], "short": []} for p in ("C1", "C2")}
        for w in range(EVAL_WORLDS):
            world_seed = EVAL_WORLD_START + game_index * EVAL_WORLDS + w
            for label, move in (
                ("long", pair["long_move"]),
                ("short", pair["short_move"]),
            ):
                al, ol, sl = _static_scores(view, move, world_seed, actor)
                ar, orr, sr = _reply_scores(view, move, world_seed, actor)
                outcomes["C1"][label].append((al, ol, sl))
                outcomes["C2"][label].append((ar, orr, sr))
        agg = {}
        for policy in ("C1", "C2"):
            agg[policy] = {}
            for label in ("long", "short"):
                vals = outcomes[policy][label]
                agg[policy][label] = {
                    "actor": float(statistics.fmean(v[0] for v in vals)),
                    "opp": float(statistics.fmean(v[1] for v in vals)),
                    "spread": float(statistics.fmean(v[2] for v in vals)),
                }
        row.update(
            {
                "status": "pair",
                **{
                    k: v
                    for k, v in pair.items()
                    if k not in ("long_move", "short_move")
                },
                "outcomes": agg,
            }
        )
        rows.append(row)
    return rows


def _pred(model, row, fpm_override=None):
    columns = model["columns"]
    beta = model["beta"]
    vals = [1.0]
    for col in columns[1:]:
        if col == "finite_pool_marginal" and fpm_override is not None:
            vals.append(float(fpm_override))
        else:
            vals.append(float(row[col]))
    return float(np.dot(beta, np.asarray(vals, dtype=np.float64)))


def _bootstrap_mean_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"mean": float(arr.mean()), "ci95": [float(lo), float(hi)], "n": len(arr)}


def _bootstrap_stratified_interaction(fav_values, poor_values, seed):
    fav = np.asarray(fav_values, dtype=np.float64)
    poor = np.asarray(poor_values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    fav_draws = fav[rng.integers(0, len(fav), size=(20000, len(fav)))].mean(axis=1)
    poor_draws = poor[rng.integers(0, len(poor), size=(20000, len(poor)))].mean(axis=1)
    draws = fav_draws - poor_draws
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "favorable_mean": float(fav.mean()),
        "poor_mean": float(poor.mean()),
        "interaction": float(fav.mean() - poor.mean()),
        "ci95": [float(lo), float(hi)],
        "favorable_n": len(fav),
        "poor_n": len(poor),
    }


def _all_games_cluster_net(pair_diffs_by_index: dict[int, float], seed):
    arr = np.zeros(HOLDOUT_GAMES, dtype=np.float64)
    for idx, value in pair_diffs_by_index.items():
        arr[idx] = value
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, HOLDOUT_GAMES, size=(20000, HOLDOUT_GAMES))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"mean": float(arr.mean()), "ci95": [float(lo), float(hi)]}


def run_holdout(workers: int):
    if RESULTS_PATH.exists():
        raise FileExistsError("refusing to overwrite RENEW-TURN results")
    train = json.loads(TRAIN_PATH.read_text(encoding="utf-8"))
    if train.get("status") != "frozen":
        raise RuntimeError("RENEW-TURN training did not freeze models")
    t0 = time.perf_counter()
    items = [(i, HOLDOUT_GAME_START + i) for i in range(HOLDOUT_GAMES)]
    chunks = [
        (HOLDOUT_PRESELECT_START, items[i : i + CHUNK_GAMES])
        for i in range(0, len(items), CHUNK_GAMES)
    ]
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_holdout_chunk, c) for c in chunks]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.extend(fut.result())
            if i % 16 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "holdout",
                            "chunks": i,
                            "games": len(rows),
                            "pairs": sum(1 for r in rows if r["status"] == "pair"),
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    rows.sort(key=lambda r: r["game_index"])
    pair_rows = [r for r in rows if r["status"] == "pair"]
    counts = Counter(r["status"] for r in rows)
    if len(pair_rows) < MIN_PAIR_GAMES:
        result = {
            "schema": "mitsake-renew-turn-results/v1",
            "experiment": "RENEW-TURN",
            "status": "insufficient_holdout_pairs",
            "status_counts": dict(counts),
            "pair_roots": len(pair_rows),
            "min_pair_games": MIN_PAIR_GAMES,
            "rows": [],
        }
        RESULTS_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    const_model = train["constant_model"]
    cand_model = train["finite_pool_model"]
    shuf_model = train["shuffled_model"]
    median_supply = float(train["median_supply_quality"])
    rng = np.random.default_rng(SHUFFLE_HOLDOUT_SEED)
    perm = rng.permutation(len(pair_rows))
    for pos, row in enumerate(pair_rows):
        row["finite_pool_marginal_shuffled"] = float(
            pair_rows[int(perm[pos])]["finite_pool_marginal"]
        )
        row["pred_const"] = _pred(const_model, row)
        row["pred_cand"] = _pred(cand_model, row)
        row["pred_shuf"] = _pred(shuf_model, row, row["finite_pool_marginal_shuffled"])
        for policy, key in (
            ("constant", "pred_const"),
            ("candidate", "pred_cand"),
            ("shuffled", "pred_shuf"),
        ):
            row[f"{policy}_action"] = "long" if row[key] > 0 else "short"
        row["favorable_stratum"] = bool(
            float(row["supply_quality"]) >= median_supply
        )
    # Evaluate paired policy deltas and observational interaction.
    policy_comparisons = {}
    for cont in ("C1", "C2"):
        def _selected_spread(row, pol):
            return float(row["outcomes"][cont][row[f"{pol}_action"]]["spread"])

        def _selected_actor(row, pol):
            return float(row["outcomes"][cont][row[f"{pol}_action"]]["actor"])

        def _selected_opp(row, pol):
            return float(row["outcomes"][cont][row[f"{pol}_action"]]["opp"])

        cand_const = [
            _selected_spread(r, "candidate") - _selected_spread(r, "constant")
            for r in pair_rows
        ]
        cand_shuf = [
            _selected_spread(r, "candidate") - _selected_spread(r, "shuffled")
            for r in pair_rows
        ]
        shuf_const = [
            _selected_spread(r, "shuffled") - _selected_spread(r, "constant")
            for r in pair_rows
        ]
        obs_long_short = [
            float(r["outcomes"][cont]["long"]["spread"])
            - float(r["outcomes"][cont]["short"]["spread"])
            for r in pair_rows
        ]
        obs_actor = [
            float(r["outcomes"][cont]["long"]["actor"])
            - float(r["outcomes"][cont]["short"]["actor"])
            for r in pair_rows
        ]
        obs_opp = [
            float(r["outcomes"][cont]["long"]["opp"])
            - float(r["outcomes"][cont]["short"]["opp"])
            for r in pair_rows
        ]
        fav = [
            obs_long_short[i]
            for i, r in enumerate(pair_rows)
            if r["favorable_stratum"]
        ]
        poor = [
            obs_long_short[i]
            for i, r in enumerate(pair_rows)
            if not r["favorable_stratum"]
        ]
        fav_actor = [
            obs_actor[i]
            for i, r in enumerate(pair_rows)
            if r["favorable_stratum"]
        ]
        poor_actor = [
            obs_actor[i]
            for i, r in enumerate(pair_rows)
            if not r["favorable_stratum"]
        ]
        fav_opp = [
            obs_opp[i]
            for i, r in enumerate(pair_rows)
            if r["favorable_stratum"]
        ]
        poor_opp = [
            obs_opp[i]
            for i, r in enumerate(pair_rows)
            if not r["favorable_stratum"]
        ]
        pair_index = {int(r["game_index"]): val for r, val in zip(pair_rows, cand_const)}
        policy_comparisons[cont] = {
            "candidate_minus_constant": _bootstrap_mean_ci(cand_const, BOOTSTRAP_SEED + (0 if cont == "C1" else 20)),
            "candidate_minus_shuffled": _bootstrap_mean_ci(cand_shuf, BOOTSTRAP_SEED + (1 if cont == "C1" else 21)),
            "shuffled_minus_constant": _bootstrap_mean_ci(shuf_const, BOOTSTRAP_SEED + (2 if cont == "C1" else 22)),
            "candidate_all_game_weighted_net_vs_constant": _all_games_cluster_net(pair_index, BOOTSTRAP_SEED + (3 if cont == "C1" else 23)),
            "observational_long_minus_short": _bootstrap_mean_ci(obs_long_short, BOOTSTRAP_SEED + (4 if cont == "C1" else 24)),
            "supply_interaction_favorable_minus_poor": _bootstrap_stratified_interaction(fav, poor, BOOTSTRAP_SEED + (5 if cont == "C1" else 25)),
            "own_score_strata": {
                "favorable_mean": float(statistics.fmean(fav_actor)) if fav_actor else None,
                "poor_mean": float(statistics.fmean(poor_actor)) if poor_actor else None,
            },
            "opp_score_strata": {
                "favorable_mean": float(statistics.fmean(fav_opp)) if fav_opp else None,
                "poor_mean": float(statistics.fmean(poor_opp)) if poor_opp else None,
            },
        }
    cand_coeff = float(cand_model["beta"][2])  # [intercept,d_extra,fpm,...]
    c1 = policy_comparisons["C1"]
    gates = {
        "training_finite_pool_coeff_positive": bool(cand_coeff > 0.0),
        "holdout_supply_interaction_ge_1_ci_lower_gt_0": bool(
            c1["supply_interaction_favorable_minus_poor"]["interaction"] >= 1.0
            and c1["supply_interaction_favorable_minus_poor"]["ci95"][0] > 0.0
        ),
        "c1_candidate_minus_constant_ci_lower_gt_0": bool(
            c1["candidate_minus_constant"]["ci95"][0] > 0.0
        ),
        "c1_candidate_minus_shuffled_ci_lower_gt_0": bool(
            c1["candidate_minus_shuffled"]["ci95"][0] > 0.0
        ),
        "pair_coverage_train_holdout": bool(
            len(pair_rows) >= MIN_PAIR_GAMES and train["pair_roots"] >= MIN_PAIR_GAMES
        ),
    }
    passed = all(gates.values())
    result = {
        "schema": "mitsake-renew-turn-results/v1",
        "experiment": "RENEW-TURN",
        "status": "passed" if passed else "failed",
        "gates": gates,
        "status_counts": dict(counts),
        "pair_roots": len(pair_rows),
        "pair_rate_all_holdout_games": len(pair_rows) / float(len(rows)),
        "training": {
            "pair_roots": train["pair_roots"],
            "pair_rate_all_train_games": train["pair_rate_all_train_games"],
            "median_supply_quality": median_supply,
            "constant_model": const_model,
            "finite_pool_model": cand_model,
            "shuffled_model": shuf_model,
        },
        "policy_comparisons": policy_comparisons,
        "rows": [
            {k: v for k, v in r.items() if k != "long_move" and k != "short_move"}
            for r in pair_rows
        ],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULTS_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    compact = {k: v for k, v in result.items() if k != "rows"}
    print(json.dumps(compact, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("train", "holdout"), required=True)
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    if args.stage == "train":
        run_train(args.workers)
    else:
        run_holdout(args.workers)


if __name__ == "__main__":
    main()
