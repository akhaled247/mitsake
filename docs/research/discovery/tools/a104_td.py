"""A104 temporal-difference afterstate model local development screen."""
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
FREEZE_PATH = DISCOVERY / "A104_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A104_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A104_HOLDOUT_RESULTS_2026-12-28.json"
TRAIN_ROWS_PATH = DISCOVERY / "A104_TRAINING_ROWS_2026-12-28.jsonl.gz"
TRAIN_DECISIONS_PATH = DISCOVERY / "A104_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a104_td_weights.json"

TRAIN_GAME_START = 9200000001
TRAIN_GAMES = 400
CALIB_START = 9200100001
CALIB_GAMES = 120
ROOT_START = 9200200001
ROOT_MAX = 9200200160
ROOTS = 80
SEL_START = 9200300001
SEL_WORLDS = 12
EVAL_START = 9200400001
EVAL_WORLDS = 16
AGENT_START = 9200500001
BOOT_SEED = 9200600001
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
            raise RuntimeError("A104 training game exceeded plies")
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
        raise FileExistsError("refusing to overwrite A104 frozen model")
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
        raise RuntimeError("insufficient A104 train games")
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
    with gzip.open(TRAIN_ROWS_PATH, "wt", encoding="utf-8") as f:
        for row in states:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    with gzip.open(TRAIN_DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for row in decisions:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    weights_payload = {
        "schema": "mitsake-a104-td-weights/v1",
        "experiment": "A104",
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "td_candidate_weights": [float(v) for v in w_c],
        "td_base_weights": [float(v) for v in w_b],
        "supervised_base_weights": [float(v) for v in w_sup],
        "ridge_alpha": RIDGE_ALPHA,
    }
    WEIGHTS_PATH.write_text(json.dumps(weights_payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a104-model-freeze/v1",
        "experiment": "A104",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a104_td_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "td_candidate_weights": [float(v) for v in w_c],
        "td_base_weights": [float(v) for v in w_b],
        "supervised_base_weights": [float(v) for v in w_sup],
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_start": used[0],
            "train_last": used[-1],
            "train_games": len(used),
            "calib_start": CALIB_START,
            "calib_games": CALIB_GAMES,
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
        "schema": "mitsake-a104-training-evidence/v1",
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


def _collect_calib_full(lex, seeds):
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
                        "player": a,
                        "margin": int(view.scores[a] - view.scores[1 - a]),
                        "features": [float(x) for x in feat],
                        "base_features": [float(x) for x in base],
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for row in pending:
            a = int(row["player"])
            row["terminal_spread"] = int(final[a] - final[1 - a])
            rows.append(row)
    return rows


def _pred_error(weights, rows):
    wc = np.asarray(weights["td_candidate_weights"], dtype=np.float64)
    wb = np.asarray(weights["td_base_weights"], dtype=np.float64)
    ws = np.asarray(weights["supervised_base_weights"], dtype=np.float64)
    groups = {}
    for r in rows:
        Xc = np.asarray(r["features"], dtype=np.float64)
        Xb = np.asarray(r["base_features"], dtype=np.float64)
        y = float(r["terminal_spread"])
        pc = float(wc @ Xc)
        pb = float(wb @ Xb)
        ps = float(ws @ np.concatenate(([1.0], Xb)))
        pm = float(r["margin"])
        g = int(r["game_seed"])
        groups.setdefault(g, [[], [], [], []])
        for idx, pred in enumerate((pc, pb, ps, pm)):
            groups[g][idx].append((pred - y) ** 2)
    seeds = sorted(groups)
    # candidate vs margin control; candidate vs base TD; supervised control
    cand = np.asarray([np.mean(groups[s][0]) for s in seeds])
    base_td = np.asarray([np.mean(groups[s][1]) for s in seeds])
    sup = np.asarray([np.mean(groups[s][2]) for s in seeds])
    margin = np.asarray([np.mean(groups[s][3]) for s in seeds])
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(seeds), size=(20000, len(seeds)))
    d_margin = (cand - margin)[idx].mean(axis=1)
    d_base = (cand - base_td)[idx].mean(axis=1)
    d_sup = (cand - sup)[idx].mean(axis=1)
    q = lambda draws: [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]
    return {
        "rows": len(rows),
        "games": len(seeds),
        "mse_candidate": float(cand.mean()),
        "mse_margin_control": float(margin.mean()),
        "mse_base_td": float(base_td.mean()),
        "mse_supervised_base": float(sup.mean()),
        "rmse_candidate": float(np.sqrt(cand.mean())),
        "rmse_margin_control": float(np.sqrt(margin.mean())),
        "rmse_base_td": float(np.sqrt(base_td.mean())),
        "rmse_supervised_base": float(np.sqrt(sup.mean())),
        "candidate_minus_margin_mse": float((cand - margin).mean()),
        "candidate_minus_margin_ci95": q(d_margin),
        "candidate_minus_base_td_mse": float((cand - base_td).mean()),
        "candidate_minus_base_td_ci95": q(d_base),
        "candidate_minus_supervised_mse": float((cand - sup).mean()),
        "candidate_minus_supervised_ci95": q(d_sup),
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
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    vc = {i: 0.0 for i in eligible}
    vm = {i: 0.0 for i in eligible}
    for i in eligible:
        move = support[i]
        ac = am = 0.0
        for ws in sel_seeds:
            game = make_public_world(view, ws)
            game.apply(move)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp(spread)
                ac += float(spread)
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
                am += float(spread)
                continue
            pv = game.public_view()
            feat, _ = post_reply_features(pv, game.history)
            ac += float(wc @ np.asarray(feat, dtype=np.float64))
            am += float(pv.scores[actor] - pv.scores[1 - actor])
        n = float(SEL_WORLDS)
        vc[i] = ac / n
        vm[i] = am / n
    bc = max(eligible, key=lambda i: (vc[i], -i))
    bm = max(eligible, key=lambda i: (vm[i], -i))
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
        "margin_index": int(bm),
        "native_index": int(ni),
        "select_ms": (time.perf_counter() - t0) * 1000.0,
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
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            scores = finish_terminal_world(g)
            spreads.append(int(scores[actor]) - int(scores[1 - actor]))
        out.append({"mean_spread": float(statistics.fmean(spreads))})
    return {"root_index": int(root_index), "invalid": False, "evaluation": out}


def _boot_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A104 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows = _collect_calib_full(
        lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES))
    )
    err = _pred_error(weights, rows)
    print(
        json.dumps(
            {
                "stage": "prediction",
                "mse_cand": err["mse_candidate"],
                "mse_margin": err["mse_margin_control"],
                "mse_supervised": err["mse_supervised_base"],
                "elapsed_s": round(time.perf_counter() - t0, 1),
            }
        ),
        flush=True,
    )
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError("insufficient A104 roots")
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in selected):
        raise RuntimeError("invalid A104 selection root")
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in evaluated):
        raise RuntimeError("invalid A104 eval root")
    ev_by = {r["root_index"]: r for r in evaluated}
    out_rows = []
    for sel in selected:
        idx = sel["root_index"]
        means = [float(x["mean_spread"]) for x in ev_by[idx]["evaluation"]]
        best = max(means)
        ci, mi, ni = sel["candidate_index"], sel["margin_index"], sel["native_index"]
        out_rows.append(
            {
                **sel,
                "eval_spread_candidate": means[ci],
                "eval_spread_margin": means[mi],
                "eval_spread_native": means[ni],
                "regret_candidate": best - means[ci],
                "regret_native": best - means[ni],
                "spread_candidate_minus_native": means[ci] - means[ni],
                "spread_candidate_minus_margin": means[ci] - means[mi],
                "switched_vs_native": ci != ni,
                "switched_vs_margin": ci != mi,
            }
        )
    c_minus_n = [float(r["spread_candidate_minus_native"]) for r in out_rows]
    c_minus_m = [float(r["spread_candidate_minus_margin"]) for r in out_rows]
    gates = {
        "prediction_mse_lt_margin": bool(err["candidate_minus_margin_mse"] < 0.0),
        "prediction_mse_ci_upper_lt_0": bool(err["candidate_minus_margin_ci95"][1] < 0.0),
        "eval_spread_gt_native": bool(
            statistics.fmean(r["eval_spread_candidate"] for r in out_rows)
            > statistics.fmean(r["eval_spread_native"] for r in out_rows)
        ),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(c_minus_n, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(out_rows) == ROOTS),
    }
    passed = all(gates.values())
    result = {
        "schema": "mitsake-a104-holdout-results/v1",
        "experiment": "A104",
        "status": "passed" if passed else "failed",
        "gates": gates,
        "prediction": err,
        "holdout_roots": len(out_rows),
        "eval_spread_mean_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in out_rows)),
        "eval_spread_mean_margin_control": float(statistics.fmean(r["eval_spread_margin"] for r in out_rows)),
        "eval_spread_mean_native": float(statistics.fmean(r["eval_spread_native"] for r in out_rows)),
        "spread_candidate_minus_native": float(statistics.fmean(c_minus_n)),
        "spread_candidate_minus_native_ci95": _boot_ci(c_minus_n, BOOT_SEED),
        "spread_candidate_minus_margin": float(statistics.fmean(c_minus_m)),
        "spread_candidate_minus_margin_ci95": _boot_ci(c_minus_m, BOOT_SEED),
        "mean_regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in out_rows)),
        "mean_regret_native": float(statistics.fmean(r["regret_native"] for r in out_rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in out_rows)),
        "switches_vs_margin": int(sum(r["switched_vs_margin"] for r in out_rows)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in out_rows)),
        "select_ms_max": float(max(r["select_ms"] for r in out_rows)),
        "rows": out_rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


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
