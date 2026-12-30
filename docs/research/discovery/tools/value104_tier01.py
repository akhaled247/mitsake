"""VALUE-104 Tier 0/1 bounded screening: temporal-difference afterstate model."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_best_play,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.value_conversion_model import (  # noqa: E402
    BASE_FEATURE_NAMES,
    CANDIDATE_FEATURE_NAMES,
    post_reply_features,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "VALUE104_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE104_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "VALUE104_TIER01_RESULTS_2026-12-29.json"
TRAIN_ROWS_PATH = DISCOVERY / "VALUE104_TRAINING_ROWS_2026-12-28.jsonl.gz"
TRAIN_DECISIONS_PATH = DISCOVERY / "VALUE104_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
WEIGHTS_PATH = DISCOVERY / "VALUE104_OPTION_WEIGHTS_2026-12-28.json"

TRAIN_GAME_START = 1840600001
TRAIN_GAMES = 300
CALIB_START = 1840100001
CALIB_GAMES = 120
ROOT_START = 1840000001
ROOT_MAX = 1840000300
DIFF_START = 1840100121
DIFF_GAMES = 120
ROOTS = 120
SEL_START = 1840200001
SEL_WORLDS = 12
EVAL_START = 1840300001
EVAL_WORLDS = 16
AGENT_START = 1840400001
BOOT_SEED = 1840500001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 1.0
MIN_BAG = 8
MIN_HISTORY = 2


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _sha(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _champion(seed):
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


def _move_key(m):
    return (
        m.kind,
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
                for p in m.placements
            )
        ),
        tuple(sorted(m.exchange)),
    )


def _mp(spread):
    return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)


def _train_game(lex, seed):
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0x41313034)
    entries = {0: [], 1: []}
    decisions = []
    ply = 0
    while not game.over:
        view = game.public_view()
        actor = int(view.player)
        if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
            feat, base = post_reply_features(view, game.history)
            entries[actor].append(
                {
                    "ply": ply,
                    "features": [float(v) for v in feat],
                    "base_features": [float(v) for v in base],
                    "actor_score": int(view.scores[actor]),
                    "opp_score": int(view.scores[1 - actor]),
                    "margin": int(view.scores[actor] - view.scores[1 - actor]),
                    "bag_count": int(view.bag_count),
                }
            )
        if int(view.bag_count) >= 20:
            support = [
                m
                for m in native_rank_search_candidates(
                    view, candidates=6, candidate_pool="equity"
                )
                if m.kind == "play"
            ]
            if support:
                floor = int(support[0].score)
                guarded = [m for m in support if int(m.score) >= floor]
                if len(guarded) >= 2:
                    idx = rng.randrange(len(guarded))
                    move = guarded[idx]
                    prop = 1.0 / len(guarded)
                    randomized = True
                else:
                    idx = 0
                    move = support[0]
                    prop = 1.0
                    randomized = False
                decisions.append(
                    {
                        "game_seed": int(seed),
                        "ply": ply,
                        "actor": actor,
                        "bag_count": int(view.bag_count),
                        "support_count": len(support),
                        "guarded_count": len(guarded),
                        "chosen_index": int(idx),
                        "propensity": float(prop),
                        "randomized": randomized,
                        "support_scores": [int(m.score) for m in support],
                        "chosen_score": int(move.score),
                    }
                )
                game.apply(move)
                ply += 1
                continue
        game.apply(static_equity_continuation(game))
        ply += 1
        if ply > 180:
            raise RuntimeError("VALUE104 training game exceeded plies")
    final = game.scores
    state_rows = []
    transitions = []
    terminals = []
    for player in (0, 1):
        seq = entries[player]
        for entry in seq:
            row = dict(entry)
            row["game_seed"] = int(seed)
            row["player"] = player
            row["terminal_spread"] = int(final[player] - final[1 - player])
            state_rows.append(row)
        for k in range(len(seq) - 1):
            r = float(
                (seq[k + 1]["actor_score"] - seq[k]["actor_score"])
                - (seq[k + 1]["opp_score"] - seq[k]["opp_score"])
            )
            transitions.append(
                {
                    "game_seed": int(seed),
                    "player": player,
                    "x_candidate": [
                        float(a - b)
                        for a, b in zip(
                            seq[k]["features"], seq[k + 1]["features"]
                        )
                    ],
                    "x_base": [
                        float(a - b)
                        for a, b in zip(
                            seq[k]["base_features"], seq[k + 1]["base_features"]
                        )
                    ],
                    "y": r,
                }
            )
        if seq:
            terminals.append(
                {
                    "game_seed": int(seed),
                    "player": player,
                    "x_candidate": [float(v) for v in seq[-1]["features"]],
                    "x_base": [float(v) for v in seq[-1]["base_features"]],
                    "y": float(final[player] - final[1 - player]),
                }
            )
    return state_rows, transitions, terminals, decisions


def _ridge_solve(rows, x_key):
    X = np.asarray([r[x_key] for r in rows], dtype=np.float64)
    y = np.asarray([r["y"] for r in rows], dtype=np.float64)
    A = X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1])
    return np.linalg.solve(A, X.T @ y)


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite VALUE104 frozen model")
    t0 = time.perf_counter()
    states = []
    transitions = []
    terminals = []
    decisions = []
    used = []
    for seed in range(TRAIN_GAME_START, TRAIN_GAME_START + TRAIN_GAMES * 2):
        if len(used) >= TRAIN_GAMES:
            break
        s, tr, te, de = _train_game(lex, seed)
        states.extend(s)
        transitions.extend(tr)
        terminals.extend(te)
        decisions.extend(de)
        used.append(int(seed))
        if len(used) % 100 == 0:
            print(
                json.dumps(
                    {
                        "stage": "train",
                        "games": len(used),
                        "states": len(states),
                        "transitions": len(transitions),
                        "terminals": len(terminals),
                        "elapsed_s": round(time.perf_counter() - t0, 1),
                    }
                ),
                flush=True,
            )
    if len(used) != TRAIN_GAMES:
        raise RuntimeError("insufficient VALUE104 train games")
    all_td_rows_c = transitions + terminals
    all_td_rows_b = transitions + terminals
    w_c = _ridge_solve(all_td_rows_c, "x_candidate")
    w_b = _ridge_solve(all_td_rows_b, "x_base")
    # supervised margin+bag control: final spread on all states with intercept
    Xb = np.asarray([r["base_features"] for r in states], dtype=np.float64)
    yb = np.asarray([r["terminal_spread"] for r in states], dtype=np.float64)
    Xba = np.concatenate((np.ones((len(Xb), 1)), Xb), axis=1)
    w_sup = np.linalg.solve(
        Xba.T @ Xba + RIDGE_ALPHA * np.diag([0.0] + [1.0] * Xb.shape[1]),
        Xba.T @ yb,
    )
    by_player = {}
    for r in states:
        by_player.setdefault((int(r["game_seed"]), int(r["player"])), []).append(r)
    cand_rows = []
    step_rows = []
    for key in sorted(by_player):
        seq = sorted(by_player[key], key=lambda r: int(r["ply"]))
        for idx, r in enumerate(seq):
            curr_m = float(r["margin"])
            if idx + 1 < len(seq):
                nxt = seq[idx + 1]
                reward = float(nxt["margin"]) - curr_m
                vnext = float(w_c @ np.asarray(nxt["features"], dtype=np.float64))
                y_cand = reward + vnext
            else:
                reward = float(r["terminal_spread"]) - curr_m
                y_cand = float(r["terminal_spread"])
            cand_rows.append({"features": r["features"], "y": y_cand})
            step_rows.append({"features": r["features"], "y": reward})
    Xcc = np.asarray([r["features"] for r in cand_rows], dtype=np.float64)
    ycc = np.asarray([r["y"] for r in cand_rows], dtype=np.float64)
    Xca = np.concatenate((np.ones((len(Xcc), 1)), Xcc), axis=1)
    w_cand = np.linalg.solve(
        Xca.T @ Xca + RIDGE_ALPHA * np.diag([0.0] + [1.0] * Xcc.shape[1]),
        Xca.T @ ycc,
    )
    Xss = np.asarray([r["features"] for r in step_rows], dtype=np.float64)
    ys = np.asarray([r["y"] for r in step_rows], dtype=np.float64)
    Xsa = np.concatenate((np.ones((len(Xss), 1)), Xss), axis=1)
    w_step = np.linalg.solve(
        Xsa.T @ Xsa + RIDGE_ALPHA * np.diag([0.0] + [1.0] * Xss.shape[1]),
        Xsa.T @ ys,
    )
    with gzip.open(TRAIN_ROWS_PATH, "wt", encoding="utf-8") as f:
        for row in states:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    with gzip.open(TRAIN_DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for row in decisions:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    weights_payload = {
        "schema": "mitsake-value104-weights/v1",
        "experiment": "VALUE104",
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "td_candidate_weights": [float(v) for v in w_c],
        "td_base_weights": [float(v) for v in w_b],
        "supervised_base_weights": [float(v) for v in w_sup],
        "candidate_target_weights": [float(v) for v in w_cand],
        "step_reward_weights": [float(v) for v in w_step],
        "ridge_alpha": RIDGE_ALPHA,
    }
    WEIGHTS_PATH.write_text(json.dumps(weights_payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-value104-model-freeze/v1",
        "experiment": "VALUE104",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "docs/research/discovery/VALUE104_OPTION_WEIGHTS_2026-12-28.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "td_candidate_weights": [float(v) for v in w_c],
        "td_base_weights": [float(v) for v in w_b],
        "supervised_base_weights": [float(v) for v in w_sup],
        "candidate_target_weights": [float(v) for v in w_cand],
        "step_reward_weights": [float(v) for v in w_step],
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_start": used[0],
            "train_last": used[-1],
            "train_games": len(used),
            "calib_start": CALIB_START,
            "calib_games": CALIB_GAMES,
            "diff_start": DIFF_START,
            "diff_games": DIFF_GAMES,
            "root_start": ROOT_START,
            "root_max": ROOT_MAX,
            "roots": ROOTS,
            "selection_start": SEL_START,
            "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START,
            "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START,
            "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "state_rows": len(states),
            "transition_rows": len(transitions),
            "terminal_rows": len(terminals),
            "decisions_logged": len(decisions),
            "randomized_decisions": int(sum(d["randomized"] for d in decisions)),
            "rows_sha256": _sha(TRAIN_ROWS_PATH),
            "decisions_sha256": _sha(TRAIN_DECISIONS_PATH),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value104-training-evidence/v1",
        "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"],
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _collect_calib(lex, seeds):
    rows = []
    for seed in seeds:
        game = Game.new(lex, seed=seed)
        pending = []
        while not game.over:
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                view = game.public_view()
                feat, base = post_reply_features(view, game.history)
                a = int(view.player)
                pending.append(
                    {
                        "game_seed": int(seed),
                        "margin": int(view.scores[a] - view.scores[1 - a]),
                        "features": [float(x) for x in feat],
                        "base_features": [float(x) for x in base],
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for row in pending:
            row["terminal_spread"] = int(final[int(row.get("player", 0))] - 0)
            rows.append(row)
        # recompute actor-relative target using player stored? need be exact
    return rows


def _collect_calib_policy(lex, seeds, use_native_policy):
    rows = []
    for seed in seeds:
        game = Game.new(lex, seed=seed)
        seqs = {0: [], 1: []}
        while not game.over:
            view = game.public_view()
            a = int(view.player)
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                feat, base = post_reply_features(view, game.history)
                seqs[a].append({
                    "game_seed": int(seed), "player": a,
                    "ply": len(game.history),
                    "margin": int(view.scores[a] - view.scores[1 - a]),
                    "features": [float(x) for x in feat],
                    "base_features": [float(x) for x in base],
                })
            if use_native_policy:
                best = native_best_play(view.board, view.rack, view.lexicon).best
                mv = best if best is not None else static_equity_continuation(game)
            else:
                mv = static_equity_continuation(game)
            game.apply(mv)
        final = game.scores
        for a in (0, 1):
            seq = seqs[a]
            final_margin = int(final[a] - final[1 - a])
            for k, row in enumerate(seq):
                row["terminal_spread"] = final_margin
                if k + 3 < len(seq):
                    target_margin = int(seq[k + 3]["margin"])
                else:
                    target_margin = final_margin
                row["three_turn_net"] = float(target_margin - int(row["margin"]))
                rows.append(row)
    return rows


def _pred_all(weights, rows_by_policy):
    wc = np.asarray(weights["td_candidate_weights"], dtype=np.float64)
    wstep = np.asarray(weights["step_reward_weights"], dtype=np.float64)
    wcand = np.asarray(weights["candidate_target_weights"], dtype=np.float64)
    per_policy = {}
    all_cand_err = []
    all_step_err = []
    grouped = {}
    for pname, rows in rows_by_policy.items():
        cand_e = []
        step_e = []
        td_sq = []
        margin_sq = []
        for r in rows:
            X = np.asarray(r["features"], dtype=np.float64)
            xa = np.concatenate(([1.0], X))
            y3 = float(r["three_turn_net"])
            pred_c = float(wcand @ xa)
            pred_s = 3.0 * float(wstep @ xa)
            cand_e.append((pred_c - y3) ** 2)
            step_e.append((pred_s - y3) ** 2)
            all_cand_err.append((pred_c - y3) ** 2)
            all_step_err.append((pred_s - y3) ** 2)
            yt = float(r["terminal_spread"])
            td_sq.append((float(wc @ X) - yt) ** 2)
            margin_sq.append((float(r["margin"]) - yt) ** 2)
            g = (pname, int(r["game_seed"]))
            grouped.setdefault(g, [[], [], []])
            grouped[g][0].append(td_sq[-1])
            grouped[g][1].append(margin_sq[-1])
            grouped[g][2].append((pred_c - y3) ** 2)
        rmse_c = float(np.sqrt(statistics.fmean(cand_e)))
        rmse_s = float(np.sqrt(statistics.fmean(step_e)))
        per_policy[pname] = {
            "rows": len(rows),
            "rmse_candidate": rmse_c,
            "rmse_one_step_control": rmse_s,
            "relative_reduction": float((rmse_s - rmse_c) / rmse_s) if rmse_s else 0.0,
            "td_mse_candidate": float(statistics.fmean(td_sq)),
            "td_mse_margin_control": float(statistics.fmean(margin_sq)),
        }
    keys = sorted(grouped)
    td_g = np.asarray([np.mean(grouped[k][0]) for k in keys])
    margin_g = np.asarray([np.mean(grouped[k][1]) for k in keys])
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(keys), size=(20000, len(keys)))
    delta = (td_g - margin_g)[idx].mean(axis=1)
    ci = [float(np.percentile(delta, 2.5)), float(np.percentile(delta, 97.5))]
    sse_c = float(np.sum(all_cand_err))
    sse_s = float(np.sum(all_step_err))
    n = len(all_cand_err)
    f_transfer = float(((sse_s - sse_c) / 1.0) / (sse_c / max(1.0, n - 14.0))) if sse_c > 0 else 0.0
    return {
        "per_policy": per_policy,
        "td_mse_candidate": float(td_g.mean()),
        "td_mse_margin_control": float(margin_g.mean()),
        "td_mse_candidate_minus_margin": float((td_g - margin_g).mean()),
        "td_mse_candidate_minus_margin_ci95": ci,
        "transfer_f": f_transfer,
        "rows_total": n,
    }


def _root_from_seed(lex, seed, plies):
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
    support = [
        m
        for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        if m.kind == "play"
    ]
    if len(support) < 2:
        return None
    if len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _selection_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    wc = np.asarray(weights["td_candidate_weights"], dtype=np.float64)
    wstep = np.asarray(weights["step_reward_weights"], dtype=np.float64)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    vc = {i: 0.0 for i in eligible}
    vb = {i: 0.0 for i in eligible}
    vm = {i: 0.0 for i in eligible}
    for i in eligible:
        move = support[i]
        ac = ab = am = 0.0
        for ws in sel_seeds:
            game = make_public_world(view, ws)
            game.apply(move)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp(spread)
                ac += float(spread)
                ab += float(spread)
                am += float(spread)
                continue
            opp = game.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(game)
            game.apply(reply)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                ac += float(spread)
                ab += float(spread)
                am += float(spread)
                continue
            pv = game.public_view()
            feat, _ = post_reply_features(pv, game.history)
            ac += float(wc @ np.asarray(feat, dtype=np.float64))
            _xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
            ab += 3.0 * float(wstep @ _xa)
            am += float(pv.scores[actor] - pv.scores[1 - actor])
        n = float(SEL_WORLDS)
        vc[i] = ac / n
        vb[i] = ab / n
        vm[i] = am / n
    bc = max(eligible, key=lambda i: (vc[i], -i))
    bb = max(eligible, key=lambda i: (vb[i], -i))
    bm = max(eligible, key=lambda i: (vm[i], -i))
    select_ms_val = (time.perf_counter() - t0) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError(f"native outside support root={root_index}")
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "plies": int(plies),
        "invalid": False,
        "actor": actor,
        "support_scores": [int(m.score) for m in support],
        "eligible_indices": eligible,
        "candidate_index": int(bc),
        "baseline_index": int(bb),
        "margin_index": int(bm),
        "native_index": int(ni),
        "select_ms": float(select_ms_val),
    }


def _eval_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    actor = int(view.player)
    seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    out = []
    for move in support:
        spreads = []
        mps = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            scores = finish_terminal_world(g)
            sp = int(scores[actor]) - int(scores[1 - actor])
            spreads.append(sp)
            mps.append(_mp(sp))
        out.append({"mean_spread": float(statistics.fmean(spreads)), "mean_mp": float(statistics.fmean(mps))})
    return {"root_index": int(root_index), "invalid": False, "evaluation": out}


def _boot_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    lex = _lexicon()
    if not FREEZE_PATH.exists() or not WEIGHTS_PATH.exists():
        raise FileNotFoundError("VALUE104 freeze/weights missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows_by_policy = {
        "static": _collect_calib_policy(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)), False),
        "native": _collect_calib_policy(lex, list(range(DIFF_START, DIFF_START + DIFF_GAMES)), True),
    }
    pred = _pred_all(weights, rows_by_policy)
    _wcand = np.asarray(weights["candidate_target_weights"], dtype=np.float64)
    _wstep = np.asarray(weights["step_reward_weights"], dtype=np.float64)
    _grouped = {}
    for _pname, _rows in rows_by_policy.items():
        for _r in _rows:
            _xa = np.concatenate(([1.0], np.asarray(_r["features"], dtype=np.float64)))
            _y3 = float(_r["three_turn_net"])
            _ce = (float(_wcand @ _xa) - _y3) ** 2
            _se = (3.0 * float(_wstep @ _xa) - _y3) ** 2
            _grouped.setdefault((_pname, int(_r["game_seed"])), []).append(_ce - _se)
    _deltas = [float(statistics.fmean(_grouped[k])) for k in sorted(_grouped)]
    se_delta = float(statistics.fmean(_deltas)); se_ci = _boot_ci(_deltas, BOOT_SEED)
    calibration = {
        "clusters": len(_deltas), "rows": int(pred["rows_total"]),
        "per_policy": pred["per_policy"],
        "se_delta_per_cluster_mean": se_delta, "se_delta_ci95": se_ci,
        "td_mse_candidate": float(pred["td_mse_candidate"]),
        "td_mse_margin_control": float(pred["td_mse_margin_control"]),
        "td_mse_candidate_minus_margin": float(pred["td_mse_candidate_minus_margin"]),
        "td_mse_candidate_minus_margin_ci95": pred["td_mse_candidate_minus_margin_ci95"],
        "transfer_f": float(pred["transfer_f"]),
    }
    print(json.dumps({"stage": "calib", "se_delta": se_delta, "per_policy": pred["per_policy"], "rows": calibration["rows"]}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE104 roots {len(roots)}")
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in selected) or len(selected) != ROOTS:
        raise RuntimeError("invalid VALUE104 selection root")
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in evaluated) or len(evaluated) != ROOTS:
        raise RuntimeError("invalid VALUE104 eval root")
    ev_by = {r["root_index"]: r for r in evaluated}
    rows = []
    for sel in selected:
        idx = sel["root_index"]
        ev = ev_by[idx]["evaluation"]
        mean_mp = [float(x["mean_mp"]) for x in ev]
        mean_spread = [float(x["mean_spread"]) for x in ev]
        ci_ = sel["candidate_index"]; bi_ = sel["baseline_index"]; ni_ = sel["native_index"]
        best = max(mean_mp)
        rows.append({
            "root_index": idx, "root_seed": int(sel["root_seed"]),
            "eval_mp_candidate": mean_mp[ci_], "eval_mp_control": mean_mp[bi_], "eval_mp_native": mean_mp[ni_],
            "eval_spread_candidate": mean_spread[ci_], "eval_spread_control": mean_spread[bi_], "eval_spread_native": mean_spread[ni_],
            "regret_candidate": best - mean_mp[ci_], "regret_control": best - mean_mp[bi_],
            "switched_vs_native": ci_ != ni_, "switched_vs_control": ci_ != bi_,
            "select_ms": float(sel["select_ms"]),
        })
    cn = [float(r["eval_spread_candidate"]) - float(r["eval_spread_native"]) for r in rows]
    cc = [float(r["eval_spread_candidate"]) - float(r["eval_spread_control"]) for r in rows]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in rows]
    regd = [float(r["regret_candidate"]) - float(r["regret_control"]) for r in rows]
    sel_ms = [float(r["select_ms"]) for r in rows]
    slow = int(sum(1 for v in sel_ms if v > 4500.0))
    sw_native = int(sum(1 for r in rows if r["switched_vs_native"]))
    tier0_pass = bool(len(rows) == ROOTS and float(statistics.fmean(sel_ms)) <= 2000.0 and slow / max(1, len(rows)) <= 0.05 and sw_native / len(rows) >= 0.01)
    tier0 = {
        "valid_roots": len(rows), "required_roots": ROOTS,
        "root_seed_min": int(roots[0][1]), "root_seed_max": int(roots[-1][1]),
        "activation_rate": 1.0, "switches_vs_native": sw_native,
        "switch_rate_vs_native": sw_native / len(rows),
        "select_ms_mean": float(statistics.fmean(sel_ms)), "select_ms_max": float(max(sel_ms)),
        "slow_roots_gt_4500ms": slow, "slow_fraction": slow / len(rows), "pass": tier0_pass,
    }
    spread_n_mean = float(statistics.fmean(cn)); spread_c_mean = float(statistics.fmean(cc)); mp_mean = float(statistics.fmean(mpd))
    spread_n_ci = _boot_ci(cn, BOOT_SEED); spread_c_ci = _boot_ci(cc, BOOT_SEED); mp_ci = _boot_ci(mpd, BOOT_SEED)
    reg_mean = float(statistics.fmean(regd)); reg_ci = _boot_ci(regd, BOOT_SEED)
    reg_q25_delta = float(np.percentile([r["regret_candidate"] for r in rows], 25) - np.percentile([r["regret_control"] for r in rows], 25))
    MEME_SPREAD = 2.0
    if (tier0_pass and se_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and reg_mean <= 0.0 and reg_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or se_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or reg_ci[0] > 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-value104-tier01/v1", "experiment": "VALUE-104", "tier": "Tier 0 + Tier 1",
        "decision": decision, "tier0": tier0, "calibration": calibration, "policy_roots": len(rows),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
        "delta_spread_candidate_minus_native": spread_n_mean, "delta_spread_native_ci95": spread_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean, "delta_spread_control_ci95": spread_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
        "delta_mp_candidate_minus_native": mp_mean, "delta_mp_ci95": mp_ci,
        "regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in rows)),
        "regret_control": float(statistics.fmean(r["regret_control"] for r in rows)),
        "regret_delta_candidate_minus_control": reg_mean, "regret_delta_ci95": reg_ci,
        "regret_q25_candidate": float(np.percentile([r["regret_candidate"] for r in rows], 25)),
        "regret_q25_control": float(np.percentile([r["regret_control"] for r in rows], 25)),
        "regret_q25_delta": reg_q25_delta,
        "switches_vs_control": int(sum(1 for r in rows if r["switched_vs_control"])),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND se_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND regret_delta mean <= 0 AND lower_quartile_regret delta <= 0",
        "prune_rule": "Tier0 fail OR se_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR regret_delta CI lower > 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
