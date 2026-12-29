"""A108 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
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
from scrabble_engine.a101_paired_advantage_model import move_features  # noqa: E402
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
RESULT_PATH = DISCOVERY / "A108_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a108_dr_weights.json"

ROOT_START = 1461000001
ROOT_MAX = 1461000300
ROOTS = 120
EVAL_START = 1461100001
EVAL_WORLDS = 16
AGENT_START = 1461200001
BOOT_SEED = 1461300001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MEME_SPREAD = 2.0


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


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


def _mp(x):
    return 1.0 if x > 0 else (0.5 if x == 0 else 0.0)


def _lin(w, feat):
    return float(np.asarray(w, dtype=np.float64) @ np.concatenate(([1.0], np.asarray(feat, dtype=np.float64))))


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


def _task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    wq = np.asarray(weights["q_weights"], dtype=np.float64)
    wdr = np.asarray(weights["dr_weights"], dtype=np.float64)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    feats = {i: np.asarray(move_features(view, support[i]), dtype=np.float64) for i in range(len(support))}
    q_vals = {i: _lin(wq, feats[i]) for i in range(len(support))}
    dr_vals = {i: _lin(wdr, feats[i]) for i in range(len(support))}
    ci = max(eligible, key=lambda i: (dr_vals[i], -i))
    bi = max(eligible, key=lambda i: (q_vals[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    select_ms = (time.perf_counter() - t0) * 1000.0
    seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    spreads, mps = {}, {}
    for i in sorted({ci, bi, ni}):
        vals = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            vals.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(vals))
        mps[i] = float(statistics.fmean([_mp(v) for v in vals]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "dr_pred": float(dr_vals[ci]), "q_pred_candidate_action": float(q_vals[ci]),
        "q_pred_control_action": float(q_vals[bi]),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi],
        "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "abs_bias_candidate": abs(dr_vals[ci] - spreads[ci]),
        "abs_bias_control": abs(q_vals[ci] - spreads[ci]),
        "abs_bias_q_selected": abs(q_vals[bi] - spreads[bi]),
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "bias_delta": abs(dr_vals[ci] - spreads[ci]) - abs(q_vals[ci] - spreads[ci]),
        "switched_vs_native": bool(ci != ni),
        "select_ms": float(select_ms),
    }


def _boot_ci(vals, seed):
    arr = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    lo, hi = np.percentile(arr[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    t0 = time.perf_counter()
    lex = _lexicon()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        plies = PREFIX_PLIES[len(roots) % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((len(roots), int(seed), int(plies)))
        seed += 1
    tier0 = {
        "valid_roots": len(roots), "required_roots": ROOTS,
        "scanned_seeds": int(seed - ROOT_START),
    }
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-a108-tier01/v1", "experiment": "A108",
            "tier": "Tier 0", "status": "blocked_insufficient_roots",
            "decision": "blocked", "tier0": tier0,
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_task, r) for r in roots]):
            rows.append(fut.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows):
        raise RuntimeError("invalid A108 Tier1 root")
    switches = int(sum(r["switched_vs_native"] for r in rows))
    select_mean = float(statistics.fmean(r["select_ms"] for r in rows))
    tier0.update({
        "activation_rate": 1.0,
        "switch_rate_vs_native": switches / len(rows),
        "switches_vs_native": switches,
        "select_ms_mean": select_mean,
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "pass": bool(switches / len(rows) >= 0.01 and select_mean <= 1000.0),
    })
    ds = [float(r["spread_candidate_minus_native"]) for r in rows]
    db = [float(r["bias_delta"]) for r in rows]
    ds_ci = _boot_ci(ds, BOOT_SEED)
    db_ci = _boot_ci(db, BOOT_SEED)
    spread_mean = float(statistics.fmean(ds))
    bias_mean = float(statistics.fmean(db))
    promote = bool(tier0["pass"] and spread_mean >= MEME_SPREAD and bias_mean <= 0.0)
    prune = bool(ds_ci[1] < MEME_SPREAD or db_ci[0] > 0.0)
    if promote:
        decision = "promote_tier2"
    elif prune:
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {
        "schema": "mitsake-a108-tier01/v1", "experiment": "A108",
        "tier": "Tier 0 + Tier 1", "decision": decision,
        "tier0": tier0,
        "roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
        "delta_spread_candidate_minus_native": spread_mean,
        "delta_spread_ci95": ds_ci,
        "delta_spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
        "abs_bias_candidate": float(statistics.fmean(r["abs_bias_candidate"] for r in rows)),
        "abs_bias_control": float(statistics.fmean(r["abs_bias_control"] for r in rows)),
        "bias_delta_candidate_minus_control": bias_mean,
        "bias_delta_ci95": db_ci,
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND delta_spread mean >= +2.0 AND bias_delta mean <= 0",
        "prune_rule": "delta_spread CI upper < +2.0 OR bias_delta CI lower > 0",
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
