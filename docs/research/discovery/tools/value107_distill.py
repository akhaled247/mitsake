"""VALUE-107 agreeing-pair ranking distillation local screen."""
from __future__ import annotations

import json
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
from scrabble_engine.evaluate import equity, leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "VALUE107_HOLDOUT_RESULTS_2026-12-28.json"
ROOT_START = 1290200001
ROOT_MAX = 1290200160
ROOTS = 40
TRAIN_ROOTS = 20
SEL_START = 1290300001
SEL_WORLDS = 8
EVAL_START = 1290400001
EVAL_WORLDS = 16
AGENT_START = 1290500001
BOOT_SEED = 1290600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE = 10.0


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _champion(seed):
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                       rollout_depth_ms_cap=2500.0, exact_endgame=True,
                       exact_endgame_tile_threshold=6, candidate_pool="equity",
                       reply_eval="max_score", rollout_utility="legacy",
                       reject_score_sacrifice_override=True,
                       total_decision_deadline_ms=5000.0,
                       search_decision_deadline_reserve_ms=250.0,
                       search_cooperative_movegen_deadline=True)


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _root_from_seed(lex, seed, plies):
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over: return None
        game.apply(static_equity_continuation(game))
    if game.over: return None
    view = game.public_view()
    if int(view.bag_count) < 20 or int(view.opponent_rack_size) <= 0: return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2 or len([m for m in support if int(m.score) >= int(support[0].score)]) < 2: return None
    return view, support


def _action_features(view, move):
    toks = remaining_letters(view.rack, move.placements)
    lv = float(leave_value(toks, lexicon_name=view.lexicon.name))
    eq = float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name))
    occupied = {(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None}
    cells = {(int(p.row), int(p.col)) for p in move.placements}
    occupied |= cells
    hooks = 0
    for (r, c) in cells:
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 15 and 0 <= nc < 15 and (nr, nc) not in occupied:
                hooks += 1
    return np.asarray([eq / 50.0, float(move.score) / 50.0, lv / 20.0,
                       float(len(move.placements)) / 7.0, float(hooks) / 20.0], dtype=np.float64)


def _root_pairs(args):
    idx, seed, plies = args
    lex = _lexicon(); made = _root_from_seed(lex, seed, plies)
    if made is None: return {"root_index": idx, "invalid": True}
    view, support = made; actor = int(view.player)
    feats = [_action_features(view, m) for m in support]
    st = []; rep = []
    worlds = [SEL_START + idx * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    for move in support:
        sa = []; sb = []
        for ws in worlds:
            g = make_public_world(view, ws); g.apply(move)
            sc = finish_terminal_world(g)
            sa.append(float(sc[actor] - sc[1 - actor]))
            g2 = make_public_world(view, ws); g2.apply(move)
            if not g2.over:
                opp = g2.public_view(); reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
                if reply is None: reply = static_equity_continuation(g2)
                g2.apply(reply)
            sc2 = finish_terminal_world(g2) if not g2.over else g2.scores
            sb.append(float(sc2[actor] - sc2[1 - actor]))
        st.append(float(statistics.fmean(sa)))
        rep.append(float(statistics.fmean(sb)))
    pairs = []
    for i in range(len(support)):
        for j in range(i + 1, len(support)):
            agree = (st[i] > st[j] and rep[i] > rep[j]) or (st[i] < st[j] and rep[i] < rep[j])
            if agree:
                label = 1 if st[i] > st[j] else -1
            else:
                label = 0
            avg_diff = (st[i] + rep[i]) - (st[j] + rep[j])
            ctrl_label = 1 if avg_diff > 0 else (-1 if avg_diff < 0 else 0)
            pairs.append({"i": i, "j": j, "agree": bool(agree), "label": int(label), "ctrl_label": int(ctrl_label)})
    return {"root_index": int(idx), "root_seed": int(seed), "invalid": False,
            "features": [f.tolist() for f in feats], "pairs": pairs,
            "support_scores": [int(m.score) for m in support],
            "score_static": st, "score_reply": rep, "actor": actor}


def _fit_rank(rows, use_agree_only):
    X = []; y = []
    for r in rows:
        F = np.asarray(r["features"], dtype=np.float64)
        for p in r["pairs"]:
            if use_agree_only:
                if not p["agree"]: continue
                lab = p["label"]
            else:
                lab = p["ctrl_label"]
            if lab == 0: continue
            X.append(F[p["i"]] - F[p["j"]]); y.append(float(lab))
    X = np.asarray(X); y = np.asarray(y)
    w = np.linalg.solve(X.T @ X + RIDGE * np.eye(X.shape[1]), X.T @ y)
    return w


def _pair_accuracy(rows, w):
    correct = total = 0
    for r in rows:
        F = np.asarray(r["features"], dtype=np.float64)
        for p in r["pairs"]:
            if p["agree"]:
                total += 1
                s = float(w @ (F[p["i"]] - F[p["j"]]))
                pred = 1 if s > 0 else (-1 if s < 0 else 0)
                if pred == p["label"]: correct += 1
    return (correct / total) if total else 0.0, total


def main():
    lex = _lexicon(); t0 = time.perf_counter()
    roots = []; seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots); plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        out = {"schema": "mitsake-value107-results/v1", "experiment": "VALUE-107",
               "status": "infeasible_roots", "valid_roots": len(roots), "required_roots": ROOTS}
        RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2)); return
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_pairs, r) for r in roots]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    train_rows = rows[:TRAIN_ROOTS]; test_rows = rows[TRAIN_ROOTS:]
    w_cand = _fit_rank(train_rows, True)
    w_ctrl = _fit_rank(train_rows, False)
    cand_acc, cand_pairs = _pair_accuracy(test_rows, w_cand)
    ctrl_acc, ctrl_pairs = _pair_accuracy(test_rows, w_ctrl)
    # coverage: agreeing pairs / all support pairs on held-out roots
    all_pairs = sum(len(r["pairs"]) for r in test_rows)
    coverage = float(cand_pairs / all_pairs) if all_pairs else 0.0
    gain = float(cand_acc - ctrl_acc)
    eps = 1e-9
    f_transfer = float((cand_acc + eps) * (1.0 - ctrl_acc + eps) / ((1.0 - cand_acc + eps) * (ctrl_acc + eps)))
    gates = {
        "pair_accuracy_gain_ge_5pp": bool(gain >= 0.05),
        "coverage_ge_30pct": bool(coverage >= 0.30),
        "transfer_f_gt_1": bool(f_transfer > 1.0),
        "candidate_accuracy_gt_half": bool(cand_acc > 0.5),
    }
    out = {"schema": "mitsake-value107-results/v1", "experiment": "VALUE-107",
           "status": "passed_prediction" if all(gates.values()) else "failed_prediction",
           "gates": gates, "train_roots": TRAIN_ROOTS, "test_roots": ROOTS - TRAIN_ROOTS,
           "test_pair_coverage": coverage, "agree_pairs": cand_pairs,
           "candidate_accuracy": cand_acc, "control_accuracy": ctrl_acc,
           "accuracy_gain": gain, "transfer_f": f_transfer,
           "candidate_weights": [float(x) for x in w_cand], "control_weights": [float(x) for x in w_ctrl],
           "policy_evaluated": False,
           "policy_reason": "local ranking screen only; A107 policy gate requires separate passed ranking stage" if not all(gates.values()) else "ranking passed but policy stage not integrated in this initial implementation",
           "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows",)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
