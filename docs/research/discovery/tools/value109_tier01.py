"""VALUE-109 Tier 0/1 bounded screening: two-round competing event hazards and continuation pricing."""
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
from scrabble_engine.evaluate import equity  # noqa: E402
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
FREEZE_PATH = DISCOVERY / "VALUE109_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE109_TRAINING_EVIDENCE_2026-12-28.json"
WEIGHTS_PATH = DISCOVERY / "VALUE109_EVENT_WEIGHTS_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "VALUE109_TIER01_RESULTS_2026-12-29.json"
DECISIONS_PATH = DISCOVERY / "VALUE109_TRAINING_DECISIONS_2026-12-28.jsonl.gz"

TRAIN_START = 1867600001
TRAIN_GAMES = 300
CALIB_START = 1867100001
CALIB_GAMES = 120
ROOT_START = 1867000001
ROOT_MAX = 1867000300
ROOTS = 120
SEL_START = 1867200001
SEL_WORLDS = 12
EVAL_START = 1867300001
EVAL_WORLDS = 16
AGENT_START = 1867400001
BOOT_SEED = 1867500001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
L2 = 1.0
MIN_HISTORY = 2
MIN_BAG = 8
POSITIONS = ("own_r1", "own_r2", "riv_r1", "riv_r2")
CLASSES = ("sub15", "ordinary", "bingo")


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
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        rollout_depth_ms_cap=2500.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _mp(x):
    return 1.0 if x > 0 else (0.5 if x == 0 else 0.0)


def _event(score, placements):
    if placements == 7:
        return 2
    if score < 15:
        return 0
    return 1


def _play_records(seed, randomized):
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0xA10901)
    snaps = []
    moves = []
    decisions = []
    ply = 0
    while not game.over:
        view = game.public_view()
        actor = int(view.player)
        if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
            feat, _ = post_reply_features(view, game.history)
            snaps.append({"ply_index": len(game.history), "actor": actor,
                          "features": [float(v) for v in feat]})
        if randomized and int(view.bag_count) >= 20:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            floor = int(support[0].score) if support else 0
            guarded = [m for m in support if int(m.score) >= floor]
            if len(guarded) >= 2:
                chosen = guarded[rng.randrange(len(guarded))]
                prop = 1.0 / len(guarded)
                decisions.append({"game_seed": int(seed), "ply": ply, "actor": actor,
                                  "guarded_count": len(guarded), "propensity": prop,
                                  "randomized": True})
                mv = chosen
            else:
                mv = static_equity_continuation(game)
        else:
            mv = static_equity_continuation(game)
        game.apply(mv)
        moves.append({
            "player": actor, "score": int(mv.score) if mv.kind == "play" else 0,
            "placements": len(mv.placements), "kind": mv.kind,
        })
        ply += 1
        if ply > 180:
            raise RuntimeError("VALUE109 plies")
    rows = []
    for snap in snaps:
        pidx = int(snap["ply_index"])
        actor = int(snap["actor"])
        fut = moves[pidx:]
        own = [m for m in fut if int(m["player"]) == actor][:2]
        riv = [m for m in fut if int(m["player"]) == 1 - actor][:2]
        if len(own) < 2 or len(riv) < 2:
            continue
        scores = [own[0]["score"], own[1]["score"], riv[0]["score"], riv[1]["score"]]
        labels = [_event(m["score"], m["placements"]) for m in (own[0], own[1], riv[0], riv[1])]
        rows.append({
            "game_seed": int(seed), "features": snap["features"],
            "labels": [int(x) for x in labels],
            "position_scores": [int(x) for x in scores],
            "y2": float(scores[0] + scores[1] - scores[2] - scores[3]),
        })
    return rows, decisions


def _train_chunk(task):
    start, count = task
    rows = []
    decisions = []
    for seed in range(start, start + count):
        r, d = _play_records(seed, True)
        rows.extend(r)
        decisions.extend(d)
    return rows, decisions


def _calib_chunk(task):
    start, count = task
    rows = []
    for seed in range(start, start + count):
        r, _ = _play_records(seed, False)
        rows.extend(r)
    return rows


def _fit_multinomial(X, y):
    n, d = X.shape
    Xa = np.concatenate((np.ones((n, 1)), X), axis=1)
    Y = np.zeros((n, 3))
    Y[np.arange(n), y] = 1.0
    W = np.zeros((3, d + 1))
    pen = np.zeros((2, d + 1))
    pen[:, 1:] = L2 / n

    def fg(Wc):
        logits = Xa @ Wc.T
        logits -= logits.max(axis=1, keepdims=True)
        P = np.exp(logits)
        P /= P.sum(axis=1, keepdims=True)
        nll = -float(np.mean(np.log(np.clip(P[np.arange(n), y], 1e-15, 1.0))))
        loss = nll + 0.5 * float(np.sum(pen * Wc[1:] * Wc[1:]))
        G = ((P - Y).T @ Xa / n)[1:] + pen * Wc[1:]
        return loss, P, G

    loss, P, G = fg(W)
    for _ in range(80):
        if float(np.max(np.abs(G))) < 1e-9:
            break
        S = P[:, :, None] * (np.eye(3)[None, :, :] - P[:, None, :])
        S2 = S[:, 1:, 1:]
        H = np.einsum("nab,nj,nk->ajbk", S2, Xa, Xa).reshape(2 * (d + 1), 2 * (d + 1)) / n
        H += np.diag(pen.ravel())
        direction = -np.linalg.solve(H, G.ravel()).reshape(2, d + 1)
        slope = float(np.sum(G * direction))
        if not np.isfinite(slope) or slope >= 0:
            break
        alpha = 1.0
        accepted = False
        for _ in range(40):
            trial = W.copy()
            trial[1:] += alpha * direction
            tl, tp, tg = fg(trial)
            if np.isfinite(tl) and tl <= loss + 1e-4 * alpha * slope:
                W, loss, P, G = trial, tl, tp, tg
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            break
    if not np.isfinite(W).all() or float(np.max(np.abs(G))) > 1e-4:
        raise RuntimeError("VALUE109 multinomial fit failed")
    return W


def _probs(W, feat):
    xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
    logits = np.asarray(W) @ xa
    logits -= logits.max()
    e = np.exp(logits)
    return e / e.sum()


def _log_loss(probs, label):
    return -float(np.log(max(1e-12, float(probs[label]))))


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing overwrite VALUE109 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows, decisions = [], []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            r, d = f.result()
            rows.extend(r)
            decisions.extend(d)
    rows.sort(key=lambda r: (r["game_seed"], len(r["features"])))
    decisions.sort(key=lambda d: (d["game_seed"], d["ply"]))
    if len(rows) < 500:
        raise RuntimeError(f"insufficient VALUE109 rows {len(rows)}")
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    models = {}
    prices = {}
    for pos_idx, pos in enumerate(POSITIONS):
        y = np.asarray([r["labels"][pos_idx] for r in rows], dtype=np.int64)
        W = _fit_multinomial(X, y)
        models[pos] = [[float(v) for v in row] for row in W]
        sc = np.asarray([r["position_scores"][pos_idx] for r in rows], dtype=np.float64)
        price = []
        for c in range(3):
            mask = y == c
            price.append(float(sc[mask].mean()) if mask.any() else float(sc.mean()))
        prices[pos] = price
    all_labels = np.concatenate([np.asarray([r["labels"][i] for r in rows], dtype=np.int64) for i in range(4)])
    counts = np.bincount(all_labels, minlength=3).astype(np.float64)
    pooled = (counts / counts.sum()).tolist()
    payload = {
        "schema": "mitsake-value109-weights/v1", "experiment": "VALUE109",
        "models": models, "prices": prices, "pooled_probs": pooled,
        "l2": L2, "positions": list(POSITIONS), "classes": list(CLASSES),
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with gzip.open(DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for d in decisions:
            f.write(json.dumps(d, sort_keys=True) + "\n")
    freeze = {
        "schema": "mitsake-value109-model-freeze/v1", "experiment": "VALUE109",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": str(WEIGHTS_PATH.relative_to(ROOT)).replace("\\", "/"),
        "weights_sha256": _sha(WEIGHTS_PATH), "l2": L2,
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "rows": len(rows), "decisions_logged": len(decisions),
            "randomized_decisions": int(sum(1 for d in decisions if d["randomized"])),
            "pooled_probs": pooled,
            "label_counts": {
                pos: np.bincount([r["labels"][i] for r in rows], minlength=3).tolist()
                for i, pos in enumerate(POSITIONS)
            },
            "prices": prices,
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value109-training-evidence/v1", "stage": "train",
        "experiment": "VALUE-109",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"], "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _collect_calib():
    chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
    rows = []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for f in as_completed([pool.submit(_calib_chunk, c) for c in chunks]):
            rows.extend(f.result())
    rows.sort(key=lambda r: (r["game_seed"], len(r["features"])))
    return rows


def _models_np(weights):
    models = {pos: np.asarray(weights["models"][pos], dtype=np.float64) for pos in POSITIONS}
    prices = {pos: np.asarray(weights["prices"][pos], dtype=np.float64) for pos in POSITIONS}
    pooled = np.asarray(weights["pooled_probs"], dtype=np.float64)
    return models, prices, pooled


def _ev(pos, probs, prices):
    return float(np.dot(probs, prices[pos]))


def _calibration_gates():
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    models, prices, pooled = _models_np(weights)
    rows = _collect_calib()
    groups = {}
    for r in rows:
        feat = np.asarray(r["features"], dtype=np.float64)
        probs = {}
        cand_ll = 0.0
        ctrl_ll = 0.0
        for i, pos in enumerate(POSITIONS):
            p = _probs(models[pos], feat)
            probs[pos] = p
            lab = int(r["labels"][i])
            cand_ll += _log_loss(p, lab)
            ctrl_ll += _log_loss(pooled, lab)
        cand_ll /= 4.0
        ctrl_ll /= 4.0
        ev_cand = (_ev("own_r1", probs["own_r1"], prices) + _ev("own_r2", probs["own_r2"], prices)
                   - _ev("riv_r1", probs["riv_r1"], prices) - _ev("riv_r2", probs["riv_r2"], prices))
        ev_pool = (_ev("own_r1", pooled, prices) + _ev("own_r2", pooled, prices)
                   - _ev("riv_r1", pooled, prices) - _ev("riv_r2", pooled, prices))
        y2 = float(r["y2"])
        g = groups.setdefault(int(r["game_seed"]), [[], [], [], [], [], []])
        g[0].append(cand_ll)
        g[1].append(ctrl_ll)
        g[2].append(abs(ev_cand - y2))
        g[3].append(abs(ev_pool - y2))
        g[4].append((ev_cand - y2) ** 2)
        g[5].append((ev_pool - y2) ** 2)
    seeds = sorted(groups)
    arr = [np.asarray([np.mean(groups[s][k]) for s in seeds], dtype=np.float64) for k in range(6)]
    cand_ll, ctrl_ll, cand_mae, ctrl_mae, cand_mse, ctrl_mse = arr
    ll_delta = cand_ll - ctrl_ll
    mae_delta = cand_mae - ctrl_mae
    ll_ci = _boot_ci(ll_delta, BOOT_SEED)
    mae_ci = _boot_ci(mae_delta, BOOT_SEED)
    rel_red = float((ctrl_ll.mean() - cand_ll.mean()) / ctrl_ll.mean()) if ctrl_ll.mean() > 0 else 0.0
    transfer_f = float(ctrl_mse.mean() / cand_mse.mean()) if cand_mse.mean() > 0 else 0.0
    gates = {
        "event_log_loss_reduction_ge_3pct": bool(rel_red >= 0.03),
        "event_log_loss_delta_ci_upper_lt_0": bool(ll_ci[1] < 0.0),
        "two_round_diff_mae_lower_ci_upper_lt_0": bool(mae_ci[1] < 0.0),
        "transfer_f_gt_1": bool(transfer_f > 1.0),
    }
    return {
        "gates": gates, "rows": len(rows), "games": len(seeds),
        "event_logloss_candidate": float(cand_ll.mean()),
        "event_logloss_control": float(ctrl_ll.mean()),
        "event_logloss_delta": float(ll_delta.mean()),
        "event_logloss_delta_ci95": ll_ci,
        "event_logloss_reduction": rel_red,
        "y2_mae_candidate": float(cand_mae.mean()),
        "y2_mae_control": float(ctrl_mae.mean()),
        "y2_mae_delta": float(mae_delta.mean()),
        "y2_mae_delta_ci95": mae_ci,
        "y2_mse_candidate": float(cand_mse.mean()),
        "y2_mse_control": float(ctrl_mse.mean()),
        "transfer_f": transfer_f,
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
    floor = int(support[0].score)
    if len([m for m in support if int(m.score) >= floor]) < 2:
        return None
    return view, support


def _holdout_root(args):
    root_index, seed, plies, weights = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    models, prices, pooled = _models_np(weights)
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
    ev_pool_const = (_ev("own_r1", pooled, prices) + _ev("own_r2", pooled, prices)
                     - _ev("riv_r1", pooled, prices) - _ev("riv_r2", pooled, prices))
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    t_sel = time.perf_counter()
    vals, pool_vals, risk_diag = {}, {}, {}
    for i in eligible:
        acc = 0.0
        acc_pool = 0.0
        bingo_span = []
        sub15_span = []
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            s0 = int(support[i].score) if support[i].kind == "play" else 0
            g.apply(support[i])
            if g.over:
                term = float(int(g.scores[actor]) - int(g.scores[1 - actor]))
                acc += term
                acc_pool += term
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            o0 = int(reply.score) if reply.kind == "play" else 0
            g.apply(reply)
            if g.over:
                term = float(int(g.scores[actor]) - int(g.scores[1 - actor]))
                acc += term
                acc_pool += term
                continue
            pv = g.public_view()
            feat, _ = post_reply_features(pv, g.history)
            probs = {pos: _probs(models[pos], feat) for pos in POSITIONS}
            ev_cand = (_ev("own_r1", probs["own_r1"], prices) + _ev("own_r2", probs["own_r2"], prices)
                       - _ev("riv_r1", probs["riv_r1"], prices) - _ev("riv_r2", probs["riv_r2"], prices))
            val = float(s0 - o0) + ev_cand
            val_pool = float(s0 - o0) + ev_pool_const
            acc += val
            acc_pool += val_pool
            bingo_span.append(float(probs["own_r1"][2] + probs["own_r2"][2] - probs["riv_r1"][2] - probs["riv_r2"][2]))
            sub15_span.append(float(probs["own_r1"][0] + probs["own_r2"][0] - probs["riv_r1"][0] - probs["riv_r2"][0]))
        vals[i] = acc / SEL_WORLDS
        pool_vals[i] = acc_pool / SEL_WORLDS
        risk_diag[i] = {
            "bingo_risk": float(statistics.fmean(bingo_span)) if bingo_span else 0.0,
            "sub15_risk": float(statistics.fmean(sub15_span)) if sub15_span else 0.0,
        }
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    pi = max(eligible, key=lambda i: (pool_vals[i], -i))
    select_ms_val = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, pi, ni})
    spreads, mps, two_round = {}, {}, {}
    for i in uniq:
        ss, tr = [], []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            ss.append(float(int(sc[actor]) - int(sc[1 - actor])))
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            actor_scores = [int(support[i].score) if support[i].kind == "play" else 0]
            opp_scores = []
            # opponent reply after root
            if not g2.over:
                while not g2.over and int(g2.turn) != actor:
                    ov = static_equity_continuation(g2)
                    opp_scores.append(int(ov.score) if ov.kind == "play" else 0)
                    g2.apply(ov)
            # next actor move
            if not g2.over:
                av = static_equity_continuation(g2)
                actor_scores.append(int(av.score) if av.kind == "play" else 0)
                g2.apply(av)
            # opponent reply to next actor move
            if not g2.over:
                while not g2.over and int(g2.turn) != actor:
                    ov = static_equity_continuation(g2)
                    opp_scores.append(int(ov.score) if ov.kind == "play" else 0)
                    g2.apply(ov)
            tr.append(float(sum(actor_scores) - sum(opp_scores)))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([_mp(v) for v in ss]))
        two_round[i] = float(statistics.fmean(tr))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "candidate_index": int(ci), "control_index": int(bi),
        "pooled_index": int(pi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi],
        "eval_spread_pooled": spreads[pi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi],
        "eval_mp_pooled": mps[pi], "eval_mp_native": mps[ni],
        "two_round_candidate": two_round[ci], "two_round_control": two_round[bi],
        "two_round_pooled": two_round[pi], "two_round_native": two_round[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "two_round_delta_candidate_minus_control": two_round[ci] - two_round[bi],
        "trigger_bingo_risk_span": float(max(v["bingo_risk"] for v in risk_diag.values()) - min(v["bingo_risk"] for v in risk_diag.values())),
        "trigger_sub15_risk_span": float(max(v["sub15_risk"] for v in risk_diag.values()) - min(v["sub15_risk"] for v in risk_diag.values())),
        "switched_vs_native": ci != ni,
        "select_ms": float(select_ms_val),
    }


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    lex = _lexicon()
    if not FREEZE_PATH.exists() or not WEIGHTS_PATH.exists():
        raise FileNotFoundError("VALUE109 freeze/weights missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    calib = _calibration_gates()
    calibration = {
        "games": int(calib["games"]), "rows": int(calib["rows"]),
        "event_logloss_candidate": float(calib["event_logloss_candidate"]),
        "event_logloss_control": float(calib["event_logloss_control"]),
        "ll_delta_per_game_mean": float(calib["event_logloss_delta"]),
        "ll_delta_ci95": calib["event_logloss_delta_ci95"],
        "event_logloss_reduction": float(calib["event_logloss_reduction"]),
        "y2_mae_candidate": float(calib["y2_mae_candidate"]),
        "y2_mae_control": float(calib["y2_mae_control"]),
        "y2_mae_delta": float(calib["y2_mae_delta"]),
        "y2_mae_delta_ci95": calib["y2_mae_delta_ci95"],
        "transfer_f": float(calib["transfer_f"]),
    }
    print(json.dumps({"stage": "calib", "candidate_ll": calibration["event_logloss_candidate"], "control_ll": calibration["event_logloss_control"], "delta": calibration["ll_delta_per_game_mean"], "rows": calibration["rows"]}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), weights))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE109 roots {len(roots)}")
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_holdout_root, r) for r in roots]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows) or len(rows) != ROOTS:
        raise RuntimeError("invalid VALUE109 root")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cc = [float(r["spread_candidate_minus_control"]) for r in rows]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in rows]
    twod = [float(r["two_round_delta_candidate_minus_control"]) for r in rows]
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
    td_mean = float(statistics.fmean(twod)); td_ci = _boot_ci(twod, BOOT_SEED)
    td_q25_delta = float(np.percentile([r["two_round_candidate"] for r in rows], 25) - np.percentile([r["two_round_control"] for r in rows], 25))
    ll_delta = float(calibration["ll_delta_per_game_mean"]); ll_ci = calibration["ll_delta_ci95"]
    MEME_SPREAD = 2.0
    if (tier0_pass and ll_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and td_mean >= 0.0 and td_q25_delta >= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or ll_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or td_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-value109-tier01/v1", "experiment": "VALUE-109", "tier": "Tier 0 + Tier 1",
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
        "two_round_candidate": float(statistics.fmean(r["two_round_candidate"] for r in rows)),
        "two_round_control": float(statistics.fmean(r["two_round_control"] for r in rows)),
        "two_round_delta_candidate_minus_control": td_mean, "two_round_delta_ci95": td_ci,
        "two_round_q25_candidate": float(np.percentile([r["two_round_candidate"] for r in rows], 25)),
        "two_round_q25_control": float(np.percentile([r["two_round_control"] for r in rows], 25)),
        "two_round_q25_delta": td_q25_delta,
        "switches_vs_control": int(sum(1 for r in rows if r["candidate_index"] != r["control_index"])),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND ll_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND two_round_delta mean >= 0 AND lower_quartile_two_round delta >= 0",
        "prune_rule": "Tier0 fail OR ll_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR two_round_delta CI upper < 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
