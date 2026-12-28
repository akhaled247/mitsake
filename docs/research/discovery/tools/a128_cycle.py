"""A128 novelty-shrunk afterstate utility local screen."""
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
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A128_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A128_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A128_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a128_cycle_weights.json"
TRAIN_START = 9480000001
TRAIN_GAMES = 300
ROOT_START = 9480200001
ROOT_MAX = 9480200240
ROOTS = 80
SEL_START = 9480300001
SEL_WORLDS = 12
EVAL_START = 9480400001
EVAL_WORLDS = 16
AGENT_START = 9480500001
BOOT_SEED = 9480600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
MIN_BAG = 8


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex); ensure_rust_klv2(lex.name)
    return lex


def _sha(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _champion(seed):
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0, exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy", reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0, search_decision_deadline_reserve_ms=250.0, search_cooperative_movegen_deadline=True)


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _train_chunk(task):
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        rng = random.Random(seed ^ 0xA128)
        pending = []
        ply = 0
        while not game.over:
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                view = game.public_view()
                feat, _ = _features(view, game.history)
                pending.append([float(v) for v in feat])
            view = game.public_view()
            if int(view.bag_count) >= 20:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                if support:
                    floor = int(support[0].score)
                    guarded = [m for m in support if int(m.score) >= floor]
                    if len(guarded) >= 2:
                        move = guarded[rng.randrange(len(guarded))]
                    else:
                        move = support[0]
                    game.apply(move)
                    ply += 1
                    continue
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("A128 plies")
        # labels from final scores are actor-relative; recover actor per row
        # we did not record actor; redo with actor stored below via snapshot? simpler re-run game with actor storage impossible here
        raise RuntimeError("internal")
    return rows


def _train_chunk2(task):
    # compact correct collector with actor and final spread
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        rng = random.Random(seed ^ 0xA128)
        pending = []
        ply = 0
        while not game.over:
            view = game.public_view()
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                feat, _ = _features(view, game.history)
                pending.append({"actor": int(view.player), "features": [float(v) for v in feat]})
            if int(view.bag_count) >= 20:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                if support:
                    floor = int(support[0].score)
                    guarded = [m for m in support if int(m.score) >= floor]
                    move = guarded[rng.randrange(len(guarded))] if len(guarded) >= 2 else support[0]
                    game.apply(move)
                    ply += 1
                    continue
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("A128 plies")
        final = game.scores
        for r in pending:
            a = r["actor"]
            r["game_seed"] = int(seed)
            r["terminal_spread"] = float(final[a] - final[1 - a])
            rows.append(r)
    return rows


def _features(view, history):
    feat, base = post_reply_features(view, history)
    tokens = ["?" if t.is_blank else str(t.letter).upper() for t in view.rack]
    vowels = sum(1 for t in tokens if t in "AEIOU")
    sblank = sum(1 for t in tokens if t in "S?")
    total = max(1, sum(int(v) for v in view.unseen.values()))
    v_supply = sum(int(view.unseen.get(l, 0)) for l in "AEIOU") / total
    sb_supply = (int(view.unseen.get("S", 0)) + int(view.unseen.get("?", 0))) / total
    synergy = (vowels / 7.0) * v_supply + (sblank / 7.0) * sb_supply
    return [float(v) for v in feat] + [float(synergy)], [float(v) for v in base] + [float(synergy)]


def _ridge(X, y):
    return np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)


def _nn_scale(train_X):
    # median nearest-neighbor distance excluding self (subsample if large)
    X = np.asarray(train_X, dtype=np.float64)
    if len(X) > 1800:
        rng = np.random.default_rng(110)
        X = X[rng.choice(len(X), 1800, replace=False)]
    sq = np.sum(X * X, axis=1)
    D = sq[:, None] + sq[None, :] - 2.0 * (X @ X.T)
    np.fill_diagonal(D, np.inf)
    return float(np.median(np.sqrt(np.maximum(D.min(axis=1), 0.0))))


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A128 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk2, c) for c in chunks]):
            rows.extend(f.result())
    rows.sort(key=lambda r: (r["game_seed"], r["actor"]))
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["terminal_spread"] for r in rows], dtype=np.float64)
    w = _ridge(X, y)
    d0 = _nn_scale(X)
    payload = {
        "schema": "mitsake-a110-weights/v1", "experiment": "A128",
        "weights": [float(v) for v in w], "ridge_alpha": RIDGE_ALPHA,
        "train_matrix": X.tolist(), "d0": d0,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a110-model-freeze/v1", "experiment": "A128",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a128_cycle_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH), "ridge_alpha": RIDGE_ALPHA,
        "d0": d0, "train_rows": len(rows),
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {"schema": "mitsake-a110-training-evidence/v1", "stage": "train",
               "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
               "d0": d0, "train_rows": len(rows), "seed_bands": freeze["seed_bands"],
               "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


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
    if len(support) < 2 or len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _root_task(args):
    root_index, seed, plies, w, train_X, d0 = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    cand_vals = {i: 0.0 for i in eligible}
    ctrl_vals = {i: 0.0 for i in eligible}
    novelty_samples = []
    for i in eligible:
        move = support[i]
        ac = ab = 0.0
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            if g.over:
                sp = float(g.scores[actor] - g.scores[1 - actor])
                ac += sp; ab += sp
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            g.apply(reply)
            if g.over:
                sp = float(g.scores[actor] - g.scores[1 - actor])
                ac += sp; ab += sp
                continue
            pv = g.public_view()
            feat, _ = _features(pv, g.history)
            fv = np.asarray(feat, dtype=np.float64)
            d = float(np.sqrt(np.min(np.sum((train_X - fv) ** 2, axis=1))))
            novelty_samples.append(d)
            q = float(w @ fv)
            ac += q
            ab += q
        cand_vals[i] = ac / SEL_WORLDS
        ctrl_vals[i] = ab / SEL_WORLDS
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = eligible[0]
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    spreads = {}
    for i in range(len(support)):
        ss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
    best = max(spreads.values())
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "bag_count": int(view.bag_count),
        "novelty": float(statistics.fmean(novelty_samples)) if novelty_samples else 0.0,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spreads": [spreads[i] for i in range(len(support))],
        "best_eval_spread": float(best),
        "regret_candidate": float(best - spreads[ci]),
        "regret_control": float(best - spreads[bi]),
        "regret_native": float(best - spreads[ni]),
        "eval_spread_candidate": spreads[ci],
        "eval_spread_control": spreads[bi],
        "eval_spread_native": spreads[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "switched_vs_native": ci != ni,
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A128 freeze missing")
    payload = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    w = np.asarray(payload["weights"], dtype=np.float64)
    train_X = np.asarray(payload["train_matrix"], dtype=np.float64)
    d0 = float(payload["d0"])
    t0 = time.perf_counter()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), w, train_X, d0))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A128 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    nov = np.asarray([r["novelty"] for r in results])
    q75 = float(np.percentile(nov, 75))
    rare = [r for r in results if r["novelty"] >= q75]
    rc = [float(r["regret_candidate"]) - float(r["regret_control"]) for r in rare]
    overall_regret_delta = [float(r["regret_candidate"]) - float(r["regret_control"]) for r in results]
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    depleted = [r for r in results if int(r["bag_count"]) <= 35]
    depleted_regret_delta = [float(r["regret_candidate"]) - float(r["regret_control"]) for r in depleted]
    gates = {
        "depleted_regret_candidate_lower_than_control": bool(depleted and statistics.fmean(r["regret_candidate"] for r in depleted) < statistics.fmean(r["regret_control"] for r in depleted)),
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_gt_static_control": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_control"] for r in results)),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a110-results/v1", "experiment": "A128",
        "status": "passed" if all(gates.values()) else "failed",
        "gates": gates, "holdout_roots": len(results), "novelty_q75": q75,
        "mean_overall_regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in results)),
        "mean_overall_regret_control": float(statistics.fmean(r["regret_control"] for r in results)),
        "depleted_roots": len(depleted),
        "mean_depleted_regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in depleted)) if depleted else None,
        "mean_depleted_regret_control": float(statistics.fmean(r["regret_control"] for r in depleted)) if depleted else None,
        "mean_overall_regret_native": float(statistics.fmean(r["regret_native"] for r in results)),
        "mean_rare_regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in rare)),
        "mean_rare_regret_control": float(statistics.fmean(r["regret_control"] for r in rare)),
        "rare_regret_delta": float(statistics.fmean(rc)),
        "rare_regret_delta_ci95": _boot_ci(rc, BOOT_SEED),
        "mean_overall_regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in results)),
        "mean_overall_regret_control": float(statistics.fmean(r["regret_control"] for r in results)),
        "overall_regret_delta": float(statistics.fmean(overall_regret_delta)),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)),
        "rows": results,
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
