"""Fit E03 minimal conditional score-sacrifice guard model on fresh synthetic prefixes."""
from __future__ import annotations
import json, math, random, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "mitsake")]
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.game import Game
from scrabble_engine.agents import SearchAgent
from scrabble_engine.evaluate import leave_value, remaining_letters, exposure_penalty
from scrabble_engine.native_bridge import (
    _ensure_trie, native_rank_search_candidates, native_max_play_score_batch
)
from scrabble_engine.tiles import Tile

LEX = get_cached_lexicon(str(default_lexicon_path()))
_ensure_trie(LEX)
KW = dict(
    seed=1, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0,
    exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool="equity",
    reply_eval="max_score", rollout_utility="legacy",
    reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0,
    search_decision_deadline_reserve_ms=20.0, search_cooperative_movegen_deadline=True,
)
FEATURE_NAMES = [
    "score_gap", "leave_delta", "base_mean_gap", "turnover_delta",
    "bingo_ch", "bag_frac", "margin_frac", "opp_frac", "exposure_delta",
    "leave_len_delta", "vowel_balance_ch", "blank_kept_ch",
]


def root_view(seed: int):
    game = Game.new(LEX, seed=seed)
    for _ in range(3):
        view = game.public_view()
        ranked = native_rank_search_candidates(view, candidates=1, candidate_pool="equity")
        if not ranked:
            return None
        game.apply(ranked[0])
    return game.public_view()


def leave_info(rack, placements):
    tokens = remaining_letters(rack, placements)
    value = leave_value(tokens, lexicon_name=LEX.name)
    vowels = sum(1 for t in tokens if t in "AEIOU?")
    return tokens, value, vowels


def features_and_label(view):
    agent = SearchAgent(**{**KW, "seed": 1})
    move = agent.choose(view)
    est = list(agent.last_native_rollout_candidate_estimates or [])
    moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool="equity"))
    if not moves or len(est) != len(moves):
        return None
    if any(int(m.score) != int(e[0]) for m, e in zip(moves, est)):
        return None
    best_i = 0
    best_val = -1e18
    for i, (_, val) in enumerate(est):
        if float(val) > best_val:
            best_val = float(val); best_i = i
    if best_i == 0:
        return None
    base_move = moves[best_i]
    top_move = moves[0]
    if int(base_move.score) >= int(top_move.score):
        return None
    # public paired worlds fixed per root seed
    rng = random.Random((int(view.scores[view.player]) * 1000003 + int(view.bag_count) * 9176 + int(len(view.rack)) * 31 + sum(ord(t.letter) for t in view.rack)) & 0x7fffffff)
    unseen_counts = {str(k): int(v) for k, v in view.unseen.items() if int(v) > 0}
    racks = []
    for _ in range(48):
        pool = []
        for tok, cnt in sorted(unseen_counts.items()):
            pool.extend([tok] * cnt)
        chosen = rng.sample(pool, int(view.opponent_rack_size))
        racks.append(tuple(Tile("?", True) if t == "?" else Tile(t, False) for t in chosen))
    def boards_after(m):
        b = view.board.copy()
        for p in m.placements:
            b.place(p.row, p.col, Tile(p.letter, bool(p.is_blank)))
        return b
    b_base = boards_after(base_move)
    b_top = boards_after(top_move)
    rep_base = native_max_play_score_batch(b_base, racks, LEX)
    rep_top = native_max_play_score_batch(b_top, racks, LEX)
    tok_b, leave_b, vowels_b = leave_info(view.rack, base_move.placements)
    tok_t, leave_t, vowels_t = leave_info(view.rack, top_move.placements)
    diffs = [
        float(base_move.score - rb.max_score + leave_b) - float(top_move.score - rt.max_score + leave_t)
        for rb, rt in zip(rep_base, rep_top)
    ]
    label_diff = float(np.mean(diffs))
    bag = int(view.bag_count)
    margin = int(view.scores[view.player] - view.scores[1 - view.player])
    feats = [
        float(top_move.score - base_move.score),
        float(leave_b - leave_t),
        float(best_val - float(est[0][1])),
        float(len(base_move.placements) - len(top_move.placements)),
        1.0 if (base_move.score >= 50 or len(base_move.placements) == 7) else 0.0,
        bag / 75.0,
        margin / 100.0,
        float(view.opponent_rack_size) / 7.0,
        float(exposure_penalty(view.board, base_move.placements) - exposure_penalty(view.board, top_move.placements)),
        float(len(tok_b) - len(tok_t)),
        (float(vowels_b) / len(tok_b) if tok_b else 0.5) - (float(vowels_t) / len(tok_t) if tok_t else 0.5),
        1.0 if "?" in tok_b else 0.0,
    ]
    return {
        "features": feats,
        "label_diff": label_diff,
        "label_positive": 1 if label_diff > 0.0 else 0,
        "base_score": int(base_move.score),
        "top_score": int(top_move.score),
        "bag": bag,
        "base_mean": float(best_val),
        "top_mean": float(est[0][1]),
    }


def collect(seed_start: int, target_roots: int, label: str):
    rows = []; roots = 0; t0 = time.time()
    seed = seed_start
    while roots < target_roots:
        view = root_view(seed); seed += 1
        if view is None:
            continue
        roots += 1
        row = features_and_label(view)
        if row is not None:
            row["seed"] = seed - 1
            rows.append(row)
        if roots % 200 == 0:
            print(json.dumps({"phase": label, "roots": roots, "disagreements": len(rows), "elapsed_s": round(time.time()-t0,1)}), flush=True)
    return rows, roots, seed - 1


def fit_logistic(X, y, l2=1.0, iters=4000, lr=0.1):
    n, d = X.shape
    w = np.zeros(d, dtype=np.float64)
    b = 0.0
    for _ in range(iters):
        z = X @ w + b
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        g = p - y
        grad_w = (X.T @ g) / n + l2 * w / n
        grad_b = float(g.mean())
        w -= lr * grad_w
        b -= lr * grad_b
    return w, b


def metrics(X, y, diff, w, b, threshold=0.5):
    p = 1.0 / (1.0 + np.exp(-(X @ w + b)))
    pred = (p >= threshold).astype(int)
    acc = float((pred == y).mean())
    override = pred == 1
    return {
        "n": int(len(y)), "positive_rate": float(y.mean()),
        "sign_accuracy": acc,
        "override_count": int(override.sum()),
        "override_rate": float(override.mean()),
        "mean_diff_all": float(diff.mean()),
        "mean_diff_override": float(diff[override].mean()) if override.any() else None,
        "mean_diff_kept": float(diff[~override].mean()) if (~override).any() else None,
        "override_precision": float(y[override].mean()) if override.any() else None,
    }


def main():
    t_all = time.time()
    fit_rows, fit_roots, fit_last = collect(996000001, 800, "fit")
    hold_rows, hold_roots, hold_last = collect(997000001, 300, "holdout")
    Xf = np.array([r["features"] for r in fit_rows], dtype=np.float64)
    yf = np.array([r["label_positive"] for r in fit_rows], dtype=np.float64)
    df = np.array([r["label_diff"] for r in fit_rows], dtype=np.float64)
    Xh = np.array([r["features"] for r in hold_rows], dtype=np.float64)
    yh = np.array([r["label_positive"] for r in hold_rows], dtype=np.float64)
    dh = np.array([r["label_diff"] for r in hold_rows], dtype=np.float64)
    mean = Xf.mean(axis=0); std = Xf.std(axis=0); std[std < 1e-9] = 1.0
    Xfs = (Xf - mean) / std; Xhs = (Xh - mean) / std
    w, b = fit_logistic(Xfs, yf)
    fit_m = metrics(Xfs, yf, df, w, b)
    hold_m = metrics(Xhs, yh, dh, w, b)
    out = {
        "schema": "mitsake-e03-guard-model/v1",
        "feature_names": FEATURE_NAMES,
        "fit": {"seed_start": 996000001, "seed_end": fit_last, "roots": fit_roots, "n": len(fit_rows), "metrics": fit_m},
        "holdout": {"seed_start": 997000001, "seed_end": hold_last, "roots": hold_roots, "n": len(hold_rows), "metrics": hold_m},
        "feature_mean": [float(v) for v in mean],
        "feature_std": [float(v) for v in std],
        "weights_standardized": [float(v) for v in w],
        "bias_standardized": float(b),
        "threshold": 0.5,
        "elapsed_s": round(time.time() - t_all, 1),
    }
    out_path = Path(r"C:\Users\abdul\AppData\Local\Temp\opencode\e03_guard_fit.json")
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)

if __name__ == "__main__":
    main()
