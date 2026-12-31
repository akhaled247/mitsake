"""M0 internal H2H pilot: paired SD + cost model (see NEURAL_RESET_M0_PREREG).

100 clusters x 2 seat-swapped games. Arm A = champion depth-1 court;
Arm B = same court at rollout_depth=2/candidates=12/trials=8.
1000 ms decision deadline, 100 ms reserve (preregistered dev clock).
Common initial deal per cluster via Game.new(seed) for both seatings
(CRN-lite: identical initial racks/bag order; draw streams diverge after
differing plays). Reports paired MP/spread SDs, costs, overruns.
"""
from __future__ import annotations

import json
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402

SEED_START = 1875000001
CLUSTERS = 100
OUT = ROOT / "docs" / "research" / "architecture" / "M0_PILOT.json"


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
    """seat_of_a: player index (0/1) of arm A. Returns (spread_A_minus_B, wall_s, max_overrun_ms, decisions)."""
    game = Game.new(lex, seed=seed)
    agents = {
        seat_of_a: _agent(seed * 10 + 1, "A"),
        1 - seat_of_a: _agent(seed * 10 + 2, "B"),
    }
    t0 = time.perf_counter()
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
    wall = time.perf_counter() - t0
    spread_a = float(int(game.scores[seat_of_a]) - int(game.scores[1 - seat_of_a]))
    return spread_a, wall, max_over, decisions


def _cluster(args):
    idx, seed = args
    lex = _lexicon()
    try:
        s1, w1, o1, d1 = _play_game(lex, seed, 0)
        s2, w2, o2, d2 = _play_game(lex, seed, 1)
        # cluster spread delta (B-A): game1 A is seat0, game2 A is seat1
        d_spread = float(((-s1) + (-s2)) / 2.0)  # B-A per game averaged: game1 B-A=-s1, game2 B-A=-s2
        # A win prob per game (ties .5); B-A MP delta = mean over games of (1-2*mp_a)
        mp1 = 1.0 if s1 > 0 else (0.5 if s1 == 0 else 0.0)
        mp2 = 1.0 if s2 > 0 else (0.5 if s2 == 0 else 0.0)
        d_mp = float((((1.0 - mp1) - mp1) + ((1.0 - mp2) - mp2)) / 2.0)
        return {"cluster": idx, "seed": seed, "invalid": False,
                "spread_a_game1": s1, "spread_a_game2": s2,
                "delta_spread_b_minus_a": d_spread, "delta_mp_b_minus_a": d_mp,
                "wall_s": w1 + w2, "max_overrun_ms": max(o1, o2), "decisions": d1 + d2}
    except Exception as e:
        return {"cluster": idx, "seed": seed, "invalid": True, "error": str(e)[:200]}


def main() -> None:
    t0 = time.perf_counter()
    tasks = [(i, SEED_START + i) for i in range(CLUSTERS)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_cluster, t) for t in tasks]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["cluster"])
    valid = [r for r in rows if not r.get("invalid")]
    dsp = [r["delta_spread_b_minus_a"] for r in valid]
    dmp = [r["delta_mp_b_minus_a"] for r in valid]
    out = {
        "schema": "mitsake-m0-pilot/v1",
        "clusters_requested": CLUSTERS, "clusters_valid": len(valid),
        "invalid": [r for r in rows if r.get("invalid")],
        "delta_spread_b_minus_a_mean": float(statistics.fmean(dsp)) if dsp else None,
        "delta_spread_sd": float(statistics.stdev(dsp)) if len(dsp) > 1 else None,
        "delta_mp_b_minus_a_mean": float(statistics.fmean(dmp)) if dmp else None,
        "delta_mp_sd": float(statistics.stdev(dmp)) if len(dmp) > 1 else None,
        "wall_s_total_serial": float(sum(r["wall_s"] for r in valid)),
        "max_overrun_ms": float(max((r["max_overrun_ms"] for r in valid), default=0.0)),
        "decisions_total": int(sum(r["decisions"] for r in valid)),
        "elapsed_s": time.perf_counter() - t0,
        "rows": valid,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
