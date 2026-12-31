"""M-1 recall addendum: seed-clustered CIs + spread loss for dropped oracle winners.

The 600 audit rows come from 200 game seeds x up to 3 stratified positions
per seed (pseudoreplication). This addendum (a) recomputes recall@K
confidence intervals by bootstrapping game seeds (clusters), and
(b) for positions whose deep-oracle winner falls outside the static
top-10, evaluates the oracle move and every static top-10 move over 16
common public worlds (terminal spread, static continuation) to measure
the spread loss from dropping the winner.
"""
from __future__ import annotations

import json
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

AUDIT = ROOT / "docs" / "research" / "architecture" / "M1_RECALL_AUDIT.json"
OUT = ROOT / "docs" / "research" / "architecture" / "M1_RECALL_ADDENDUM.json"
EVAL_START = 1874000001
EVAL_WORLDS = 16
KS = (6, 10, 16, 20, 30, 50)


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _move_key(m):
    return (
        m.kind,
        tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)),
        tuple(sorted(m.exchange)),
    )


def _eval_task(args):
    idx, seed, plies, stratum = args
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over:
            return {"index": idx, "invalid": True}
        game.apply(static_equity_continuation(game))
    if game.over:
        return {"index": idx, "invalid": True}
    view = game.public_view()
    actor = int(view.player)
    ranked = native_rank_search_candidates(view, candidates=50, candidate_pool="equity")
    # oracle move must be re-derived identically to the audit: the audit
    # stored only its rank/kind, so re-run the same oracle here.
    from scrabble_engine.agents import SearchAgent
    oracle = SearchAgent(
        seed=1872100001 + idx, candidates=50, trials=16, rollout_depth=2,
        rollout_depth_ms_cap=2500.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    ).choose(view)
    seeds = [EVAL_START + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]

    def ev(move):
        ss = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        return float(statistics.fmean(ss))

    top_spreads = [ev(m) for m in ranked[:10]]
    oracle_spread = ev(oracle) if oracle.kind == "play" else None
    losses = {}
    for K in (6, 10):
        if oracle_spread is not None:
            losses[f"loss@{K}"] = float(oracle_spread - max(top_spreads[:K]))
    return {"index": idx, "seed": seed, "stratum": stratum, "invalid": False,
            "oracle_spread": oracle_spread, "top10_spreads": top_spreads,
            "losses": losses}


def main() -> None:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    rows = audit["rows"]
    by_seed = {}
    for r in rows:
        by_seed.setdefault(int(r["seed"]), []).append(r)
    seeds = sorted(by_seed)
    rng = np.random.default_rng(1874500001)
    cluster_ci = {}
    for K in KS:
        hits = {s: sum(1 for r in by_seed[s] if r["oracle_rank"] is not None and r["oracle_rank"] <= K) for s in seeds}
        tots = {s: len(by_seed[s]) for s in seeds}
        draws = []
        idxs = rng.integers(0, len(seeds), size=(2000, len(seeds)))
        for draw in idxs:
            h = sum(hits[seeds[j]] for j in draw)
            t = sum(tots[seeds[j]] for j in draw)
            draws.append(h / t if t else 0.0)
        lo, hi = np.percentile(draws, [2.5, 97.5])
        point = sum(hits.values()) / sum(tots.values())
        cluster_ci[f"recall@{K}"] = {"point": float(point), "cluster95": [float(lo), float(hi)]}
    dropped = [r for r in rows if r["oracle_rank"] is None or r["oracle_rank"] > 10]
    print("dropped@10 positions:", len(dropped), flush=True)
    tasks = [(int(r["index"]), int(r["seed"]), int(r["plies"]), r["stratum"]) for r in dropped]
    eval_rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_task, t) for t in tasks]):
            eval_rows.append(f.result())
    eval_rows.sort(key=lambda r: r["index"])
    losses6 = [r["losses"]["loss@6"] for r in eval_rows if not r.get("invalid") and "loss@6" in r.get("losses", {})]
    losses10 = [r["losses"]["loss@10"] for r in eval_rows if not r.get("invalid") and "loss@10" in r.get("losses", {})]
    out = {
        "schema": "mitsake-m1-recall-addendum/v1",
        "cluster_bootstrap": {
            "clusters": len(seeds), "positions": len(rows),
            "note": "600 positions = 200 game seeds x up to 3 stratified positions; CIs resample seeds",
            "recall": cluster_ci,
        },
        "dropped_top10_spread_loss": {
            "n_positions": len(dropped),
            "loss@10_mean": float(statistics.fmean(losses10)) if losses10 else None,
            "loss@10_values": losses10,
            "loss@6_mean_on_dropped10": float(statistics.fmean(losses6)) if losses6 else None,
            "note": "loss@K = eval spread(oracle) - max eval spread over static top-K, 16 common worlds, terminal static continuation; oracle re-derived with identical config/seed as audit",
        },
        "rows": eval_rows,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
