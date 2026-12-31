"""O0 deeper-classical confirmation panel (flags/configs only, no engine changes).

Arms (frozen in NEURAL_RESET_O0_PREREG_2026-12-31.md):
  A = champion depth-1 court (candidates=6, trials=4, rollout_depth=1)
  B = identical court except rollout_depth=2, candidates=12, trials=8
Both: 1000 ms deadline, 100 ms reserve, cooperative movegen, equity pool,
exact endgame <=6, score-sacrifice guard. 250 clusters x 2 seat-swapped
games from reserved official seeds 20304557-20304806 (M1487).
Primary: paired cluster spread (B-A), clustered bootstrap CI.
CPU metered via per-worker process_time deltas (summed) + wall seconds.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402

RESERVED_START = 20304557
BOOT_SEED = 1881100001


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _agent(seed, arm):
    kw = dict(
        seed=seed, exact_endgame=True, exact_endgame_tile_threshold=6,
        candidate_pool="equity", reply_eval="max_score",
        rollout_utility="legacy", reject_score_sacrifice_override=True,
        total_decision_deadline_ms=1000.0,
        search_decision_deadline_reserve_ms=100.0,
        search_cooperative_movegen_deadline=True,
    )
    if arm == "A":
        return SearchAgent(candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0, **kw)
    return SearchAgent(candidates=12, trials=8, rollout_depth=2, rollout_depth_ms_cap=2500.0, **kw)


def _play_game(lex, seed, seat_of_a):
    game = Game.new(lex, seed=seed)
    agents = {seat_of_a: _agent(seed * 10 + 1, "A"), 1 - seat_of_a: _agent(seed * 10 + 2, "B")}
    max_over = 0.0
    decisions = 0
    while not game.over:
        view = game.public_view()
        p = int(view.player)
        mv = agents[p].choose(view)
        decisions += 1
        st = agents[p].last_stats
        if st is not None:
            max_over = max(max_over, float(getattr(st, "decision_deadline_overrun_ms", 0.0) or 0.0))
        game.apply(mv)
    score_a = int(game.scores[seat_of_a])
    score_b = int(game.scores[1 - seat_of_a])
    return {
        "spread_b_minus_a": float(score_b - score_a),
        "mp_b": 1.0 if score_b > score_a else (0.5 if score_b == score_a else 0.0),
        "max_overrun_ms": max_over,
        "decisions": decisions,
    }


def _cluster(args):
    idx, seed = args
    lex = _lexicon()
    cpu0 = time.process_time()
    try:
        g1 = _play_game(lex, seed, 0)
        g2 = _play_game(lex, seed, 1)
        return {"cluster": idx, "seed": seed, "invalid": False,
                "delta_spread": float((g1["spread_b_minus_a"] + g2["spread_b_minus_a"]) / 2.0),
                "delta_mp": float(((g1["mp_b"] - (1.0 - g1["mp_b"])) + (g2["mp_b"] - (1.0 - g2["mp_b"]))) / 2.0),
                "max_overrun_ms": max(g1["max_overrun_ms"], g2["max_overrun_ms"]),
                "decisions": g1["decisions"] + g2["decisions"],
                "cpu_s": float(time.process_time() - cpu0)}
    except Exception as e:
        return {"cluster": idx, "seed": seed, "invalid": True, "error": str(e)[:200],
                "cpu_s": float(time.process_time() - cpu0)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-start", type=int, default=RESERVED_START)
    ap.add_argument("--clusters", type=int, default=250)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    wall0 = time.perf_counter()
    tasks = [(i, args.seed_start + i) for i in range(args.clusters)]
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for f in as_completed([pool.submit(_cluster, t) for t in tasks]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["cluster"])
    valid = [r for r in rows if not r.get("invalid")]
    dsp = np.array([r["delta_spread"] for r in valid])
    dmp = np.array([r["delta_mp"] for r in valid])
    rng = np.random.default_rng(BOOT_SEED)
    boots_s = np.array([float(np.mean(rng.choice(dsp, size=len(dsp), replace=True))) for _ in range(2000)]) if len(dsp) else np.array([])
    boots_m = np.array([float(np.mean(rng.choice(dmp, size=len(dmp), replace=True))) for _ in range(2000)]) if len(dmp) else np.array([])
    out = {
        "schema": "mitsake-o0-panel/v1",
        "seed_start": args.seed_start, "clusters_requested": args.clusters,
        "clusters_valid": len(valid),
        "invalid": [r for r in rows if r.get("invalid")],
        "delta_spread_b_minus_a_mean": float(np.mean(dsp)) if len(dsp) else None,
        "delta_spread_sd": float(np.std(dsp, ddof=1)) if len(dsp) > 1 else None,
        "delta_spread_ci95_cluster_boot2000": [float(np.percentile(boots_s, 2.5)), float(np.percentile(boots_s, 97.5))] if len(boots_s) else None,
        "delta_mp_b_minus_a_mean": float(np.mean(dmp)) if len(dmp) else None,
        "delta_mp_sd": float(np.std(dmp, ddof=1)) if len(dmp) > 1 else None,
        "delta_mp_ci95_cluster_boot2000": [float(np.percentile(boots_m, 2.5)), float(np.percentile(boots_m, 97.5))] if len(boots_m) else None,
        "max_overrun_ms": float(max((r["max_overrun_ms"] for r in valid), default=0.0)),
        "cpu_seconds_worker_sum": float(sum(r.get("cpu_s", 0.0) for r in rows)),
        "wall_seconds": float(time.perf_counter() - wall0),
        "decisions_total": int(sum(r.get("decisions", 0) for r in valid)),
        "rows": valid,
    }
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
