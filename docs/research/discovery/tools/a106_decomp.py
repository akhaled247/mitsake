"""A106 future-points decomposition local screen."""
from __future__ import annotations

import argparse
import json
import hashlib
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
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A106_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A106_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A106_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a106_decomp_weights.json"
TRAIN_START = 9220000001
TRAIN_GAMES = 400
CALIB_START = 9220100001
CALIB_GAMES = 120
ROOT_START = 9220200001
ROOT_MAX = 9220200240
ROOTS = 80
SEL_START = 9220300001
SEL_WORLDS = 12
EVAL_START = 9220400001
EVAL_WORLDS = 16
AGENT_START = 9220500001
BOOT_SEED = 9220600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 1.0
MIN_BAG = 8
MIN_HISTORY = 2


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _sha(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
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


def _mp(x):
    return 1.0 if x > 0 else (0.5 if x == 0 else 0.0)


def _ridge(X, y):
    Xa = np.concatenate((np.ones((len(X), 1)), np.asarray(X)), axis=1)
    pen = np.eye(Xa.shape[1]) * RIDGE_ALPHA
    pen[0, 0] = 0.0
    return np.linalg.solve(Xa.T @ Xa + pen, Xa.T @ np.asarray(y))


def _train_game(lex, seed):
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0x41313036)
    rows = []
    decisions = []
    ply = 0
    while not game.over:
        if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
            view = game.public_view()
            feat, base = post_reply_features(view, game.history)
            a = int(view.player)
            rows.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": a,
                    "current_actor": int(view.scores[a]),
                    "current_opp": int(view.scores[1 - a]),
                    "features": [float(v) for v in feat],
                    "base_features": [float(v) for v in base],
                }
            )
        view = game.public_view()
        if int(view.bag_count) >= 20:
            support = [
                m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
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
                        "actor": int(view.player),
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
            raise RuntimeError("A106 training exceeded plies")
    final = game.scores
    for row in rows:
        a = row["actor"]
        row["future_own"] = float(final[a] - row["current_actor"])
        row["future_rival"] = float(final[1 - a] - row["current_opp"])
        row["future_net"] = int(final[a] - final[1 - a])
    return rows, decisions


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A106 model")
    t0 = time.perf_counter()
    states, decisions, used = [], [], []
    for seed in range(TRAIN_START, TRAIN_START + TRAIN_GAMES * 2):
        if len(used) >= TRAIN_GAMES:
            break
        rows, decs = _train_game(lex, seed)
        states.extend(rows)
        decisions.extend(decs)
        used.append(int(seed))
        if len(used) % 100 == 0:
            print(json.dumps({"stage": "train", "games": len(used), "states": len(states), "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    if len(used) != TRAIN_GAMES:
        raise RuntimeError("insufficient A106 games")
    Xc = np.asarray([r["features"] for r in states], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in states], dtype=np.float64)
    y_own = np.asarray([r["future_own"] for r in states], dtype=np.float64)
    y_riv = np.asarray([r["future_rival"] for r in states], dtype=np.float64)
    y_net = np.asarray([r["future_net"] for r in states], dtype=np.float64)
    payload = {
        "schema": "mitsake-a106-weights/v1",
        "experiment": "A106",
        "own_candidate": _ridge(Xc, y_own).tolist(),
        "rival_candidate": _ridge(Xc, y_riv).tolist(),
        "own_control": _ridge(Xb, y_own).tolist(),
        "rival_control": _ridge(Xb, y_riv).tolist(),
        "combined_net": _ridge(Xc, y_net).tolist(),
        "ridge_alpha": RIDGE_ALPHA,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a106-model-freeze/v1",
        "experiment": "A106",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a106_decomp_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_start": used[0], "train_last": used[-1], "train_games": len(used),
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "states": len(states), "decisions_logged": len(decisions),
            "randomized_decisions": int(sum(d["randomized"] for d in decisions)),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a106-training-evidence/v1",
        "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"],
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _calib_rows(lex, seeds):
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
                        "current_actor": int(view.scores[a]),
                        "current_opp": int(view.scores[1 - a]),
                        "features": [float(v) for v in feat],
                        "base_features": [float(v) for v in base],
                        "actor": a,
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for r in pending:
            a = r["actor"]
            r["future_own"] = float(final[a] - r["current_actor"])
            r["future_rival"] = float(final[1 - a] - r["current_opp"])
            rows.append(r)
    return rows


def _mae_eval(w, rows):
    def pred(weights, x):
        return float(np.asarray(weights) @ np.concatenate(([1.0], np.asarray(x))))

    groups = {}
    for r in rows:
        Xc = np.asarray(r["features"])
        Xb = np.asarray(r["base_features"])
        own_c = pred(w["own_candidate"], Xc)
        own_b = pred(w["own_control"], Xb)
        riv_c = pred(w["rival_candidate"], Xc)
        riv_b = pred(w["rival_control"], Xb)
        net = pred(w["combined_net"], Xc)
        y_o, y_r = r["future_own"], r["future_rival"]
        g = int(r["game_seed"])
        groups.setdefault(g, [[], [], [], [], []])
        groups[g][0].append(abs(own_c - y_o))
        groups[g][1].append(abs(own_b - y_o))
        groups[g][2].append(abs(riv_c - y_r))
        groups[g][3].append(abs(riv_b - y_r))
        groups[g][4].append(abs(net - (y_o - y_r)))
    seeds = sorted(groups)
    arrs = [np.asarray([np.mean(groups[s][k]) for s in seeds]) for k in range(5)]
    own_c, own_b, riv_c, riv_b, net = arrs
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(seeds), size=(20000, len(seeds)))
    def ci(delta):
        draws = delta[idx].mean(axis=1)
        return [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]
    return {
        "rows": len(rows), "games": len(seeds),
        "own_mae_candidate": float(own_c.mean()),
        "own_mae_control": float(own_b.mean()),
        "own_mae_delta": float((own_c - own_b).mean()),
        "own_mae_delta_ci95": ci(own_c - own_b),
        "rival_mae_candidate": float(riv_c.mean()),
        "rival_mae_control": float(riv_b.mean()),
        "rival_mae_delta": float((riv_c - riv_b).mean()),
        "rival_mae_delta_ci95": ci(riv_c - riv_b),
        "combined_net_mae": float(net.mean()),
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
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    if len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _action_values(view, weights, baseline=False):
    _c, base = post_reply_features(view, [])
    xc, xb = np.asarray(_c), np.asarray(base)
    def pred(wts, x):
        return float(np.asarray(wts) @ np.concatenate(([1.0], x)))
    if baseline:
        return pred(weights["own_control"], xb) - pred(weights["rival_control"], xb)
    return pred(weights["own_candidate"], xc) - pred(weights["rival_candidate"], xc)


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
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    vc = {i: 0.0 for i in eligible}
    vb = {i: 0.0 for i in eligible}
    for i in eligible:
        move = support[i]
        ac = ab = 0.0
        for ws in sel_seeds:
            game = make_public_world(view, ws)
            game.apply(move)
            if game.over:
                sp = float(game.scores[actor] - game.scores[1 - actor])
                ac += sp
                ab += sp
                continue
            opp = game.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(game)
            game.apply(reply)
            if game.over:
                sp = float(game.scores[actor] - game.scores[1 - actor])
                ac += sp
                ab += sp
                continue
            pv = game.public_view()
            ac += _action_values(pv, weights, baseline=False)
            ab += _action_values(pv, weights, baseline=True)
        vc[i] = ac / SEL_WORLDS
        vb[i] = ab / SEL_WORLDS
    bc = max(eligible, key=lambda i: (vc[i], -i))
    bb = max(eligible, key=lambda i: (vb[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    return {"root_index": int(root_index), "root_seed": int(root_seed), "invalid": False, "candidate_index": int(bc), "baseline_index": int(bb), "native_index": int(ni), "select_ms": (time.perf_counter() - t0) * 1000.0}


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
        sp = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            sc = finish_terminal_world(g)
            sp.append(int(sc[actor]) - int(sc[1 - actor]))
        out.append(float(statistics.fmean(sp)))
    return {"root_index": int(root_index), "invalid": False, "evaluation": out}


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A106 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows = _calib_rows(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)))
    err = _mae_eval(weights, rows)
    pred_pass = (
        err["own_mae_delta"] < 0 and err["own_mae_delta_ci95"][1] < 0
        and err["rival_mae_delta"] < 0 and err["rival_mae_delta_ci95"][1] < 0
    )
    print(json.dumps({"stage": "mae", "prediction": err, "pass": pred_pass, "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    if not pred_pass:
        result = {"schema": "mitsake-a106-results/v1", "experiment": "A106", "status": "failed_prediction", "gates": {"both_score_errors_lower": False}, "prediction": err, "elapsed_seconds": round(time.perf_counter() - t0, 2)}
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        result = {"schema": "mitsake-a106-results/v1", "experiment": "A106", "status": "prediction_passed_insufficient_roots", "prediction": err, "valid_roots": len(roots), "required_roots": ROOTS}
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    ev = {r["root_index"]: r["evaluation"] for r in evaluated}
    out = []
    for sel in selected:
        means = ev[sel["root_index"]]
        ci, bi, ni = sel["candidate_index"], sel["baseline_index"], sel["native_index"]
        out.append({**sel, "eval_spread_candidate": means[ci], "eval_spread_baseline": means[bi], "eval_spread_native": means[ni], "spread_candidate_minus_native": means[ci] - means[ni], "spread_candidate_minus_baseline": means[ci] - means[bi], "switched_vs_native": ci != ni})
    cn = [float(r["spread_candidate_minus_native"]) for r in out]
    cb = [float(r["spread_candidate_minus_baseline"]) for r in out]
    gates = {
        "both_score_errors_lower": True,
        "eval_spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in out) > statistics.fmean(r["eval_spread_native"] for r in out)),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(out) == ROOTS),
    }
    result = {
        "schema": "mitsake-a106-results/v1", "experiment": "A106",
        "status": "passed" if all(gates.values()) else "failed_policy",
        "gates": gates, "prediction": err, "holdout_roots": len(out),
        "eval_spread_mean_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in out)),
        "eval_spread_mean_baseline": float(statistics.fmean(r["eval_spread_baseline"] for r in out)),
        "eval_spread_mean_native": float(statistics.fmean(r["eval_spread_native"] for r in out)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "spread_candidate_minus_baseline": float(statistics.fmean(cb)),
        "spread_candidate_minus_baseline_ci95": _boot_ci(cb, BOOT_SEED),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in out)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in out)),
        "select_ms_max": float(max(r["select_ms"] for r in out)),
        "rows": out, "elapsed_seconds": round(time.perf_counter() - t0, 2),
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
