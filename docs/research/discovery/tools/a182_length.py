"""A182 leave length neutrality: cross-length bias correction for static value."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from collections import defaultdict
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
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A182_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A182_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A182_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a182_length_weights.json"

TRAIN_START = 1100000001
TRAIN_GAMES = 300
CALIB_START = 1100100001
CALIB_GAMES = 120
ROOT_START = 1100200001
ROOT_MAX = 1100200240
ROOTS = 60
EVAL_START = 1100400001
EVAL_WORLDS = 16
AGENT_START = 1100500001
BOOT_SEED = 1100600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MIN_BAG = 8
MIN_LENGTH_COUNT = 5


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
    return (
        m.kind,
        tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)),
        tuple(sorted(m.exchange)),
    )


def _length_of(move):
    return len(move.placements) if move.kind == "play" else 0


def _train_chunk(task):
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        seq = {0: [], 1: []}
        plies = 0
        while not game.over:
            view = game.public_view()
            a = int(view.player)
            chosen = static_equity_continuation(game)
            eligible = len(game.history) >= 2 and len(game.bag) >= MIN_BAG and chosen.kind == "play"
            eqv = float(equity(view.board, view.rack, chosen, lexicon_name=view.lexicon.name)) if eligible else None
            seq[a].append({
                "eligible": eligible, "length": _length_of(chosen),
                "eq": eqv, "move_score": int(chosen.score),
            })
            game.apply(chosen)
            plies += 1
            if plies > 180:
                raise RuntimeError("A182 plies")
        for a in (0, 1):
            for k in range(len(seq[a]) - 1):
                e = seq[a][k]
                if not e["eligible"]:
                    continue
                nxt = seq[a][k + 1]
                rows.append({
                    "game_seed": int(seed), "length": int(e["length"]),
                    "eq": float(e["eq"]), "target": float(int(nxt["move_score"])),
                })
    return rows


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A182 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    by_len = defaultdict(list)
    for r in rows:
        by_len[int(r["length"])].append(float(r["target"]) - float(r["eq"]))
    bias = {}
    for length, vals in sorted(by_len.items()):
        bias[str(int(length))] = float(statistics.fmean(vals))
    payload = {
        "schema": "mitsake-a182-weights/v1", "experiment": "A182",
        "bias_by_length": bias, "length_counts": {str(k): len(v) for k, v in sorted(by_len.items())},
        "train_rows": len(rows),
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    residuals_c = []
    residuals_b = []
    for r in rows:
        L = str(int(r["length"]))
        res = float(r["target"]) - float(r["eq"])
        residuals_b.append(res)
        residuals_c.append(res - float(bias.get(L, 0.0)))
    train_mae_c = float(statistics.fmean([abs(x) for x in residuals_c]))
    train_mae_b = float(statistics.fmean([abs(x) for x in residuals_b]))
    freeze = {
        "schema": "mitsake-a118-model-freeze/v1", "experiment": "A182",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a182_length_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "train_rows": len(rows), "train_mae_candidate": train_mae_c,
        "train_mae_control": train_mae_b,
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a118-training-evidence/v1", "stage": "train",
        "experiment": "A182", "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "train_rows": len(rows), "train_mae_candidate": train_mae_c,
        "train_mae_control": train_mae_b, "bias_by_length": bias,
        "length_counts": payload["length_counts"], "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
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
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
    payload = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    bias = {int(k): float(v) for k, v in payload["bias_by_length"].items()}
    vals = {i: eqs[i] + bias.get(_length_of(support[i]), 0.0) for i in eligible}
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads, mps = {}, {}
    for i in uniq:
        ss = []
        for ws in eval_seeds:
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
        "candidate_length": _length_of(support[ci]),
        "candidate_bias": float(bias.get(_length_of(support[ci]), 0.0)),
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
        raise FileNotFoundError("A182 freeze missing")
    payload = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    bias = {int(k): float(v) for k, v in payload["bias_by_length"].items()}
    t0 = time.perf_counter()
    crows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            crows.extend(f.result())
    by_len_ctrl = defaultdict(list)
    by_len_cand = defaultdict(list)
    for r in crows:
        res = float(r["target"]) - float(r["eq"])
        L = int(r["length"])
        by_len_ctrl[L].append(res)
        by_len_cand[L].append(res - bias.get(L, 0.0))
    lengths = [L for L in sorted(by_len_ctrl) if len(by_len_ctrl[L]) >= MIN_LENGTH_COUNT]
    ctrl_bias = statistics.fmean(abs(statistics.fmean(by_len_ctrl[L])) for L in lengths) if lengths else 0.0
    cand_bias = statistics.fmean(abs(statistics.fmean(by_len_cand[L])) for L in lengths) if lengths else 0.0
    ctrl_mae = statistics.fmean(abs(statistics.fmean(by_len_ctrl[L])) for L in lengths) if lengths else 0.0
    cand_mae = statistics.fmean(abs(statistics.fmean(by_len_cand[L])) for L in lengths) if lengths else 0.0
    print(json.dumps({
        "stage": "calib", "length_bias_candidate": cand_bias,
        "length_bias_control": ctrl_bias, "lengths": lengths,
        "rows": len(crows),
    }), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A182 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    mpd = [float(r["mp_candidate_minus_native"]) for r in results]
    gates = {
        "length_stratified_bias_lower_than_control": bool(cand_bias < ctrl_bias),
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_native"] for r in results)),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a182-results/v1", "experiment": "A182",
        "status": "passed" if all(gates.values()) else "failed", "gates": gates,
        "holdout_roots": len(results),
        "length_bias_candidate": cand_bias, "length_bias_control": ctrl_bias,
        "length_bias_rows": len(crows), "length_bins": lengths,
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "spread_candidate_minus_control": float(statistics.fmean(cc)),
        "spread_candidate_minus_control_ci95": _boot_ci(cc, BOOT_SEED),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_candidate_minus_native": float(statistics.fmean(mpd)),
        "mp_candidate_minus_native_ci95": _boot_ci(mpd, BOOT_SEED),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)),
        "candidate_length_mean": float(statistics.fmean(r["candidate_length"] for r in results)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in results)),
        "select_ms_max": float(max(r["select_ms"] for r in results)),
        "rows": results, "elapsed_seconds": round(time.perf_counter() - t0, 2),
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
