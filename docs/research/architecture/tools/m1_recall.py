"""M-1 shortlist-recall / search-headroom audit (whitepaper Sec. 4.2).

Samples representative fresh positions stratified by bag phase from
static-equity games, ranks moves with the classical static-equity
shortlist (top-50), and compares against a wide/deep classical-search
oracle (SearchAgent candidates=50, trials=16, rollout_depth=2, 5 s
deadline, champion court otherwise). Reports recall@K for
K in {10,20,30,50}, the fraction where the static top-K drops the oracle
winner, and the static-equity loss when dropped. Public views only.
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
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402

SEED_START = 1872000001
TARGET_PER_STRATUM = 200
QUOTA = {"opening_bag_gt70": TARGET_PER_STRATUM,
         "midgame_bag_21_70": TARGET_PER_STRATUM,
         "preendgame_bag_8_20": TARGET_PER_STRATUM}
OUT = ROOT / "docs" / "research" / "architecture" / "M1_RECALL_AUDIT.json"
KS = (10, 20, 30, 50)


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _stratum(bag: int):
    if bag > 70:
        return "opening_bag_gt70"
    if bag >= 21:
        return "midgame_bag_21_70"
    if bag >= 8:
        return "preendgame_bag_8_20"
    return None


def _move_key(m):
    return (
        m.kind,
        tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)),
        tuple(sorted(m.exchange)),
    )


def _oracle(seed):
    return SearchAgent(
        seed=seed, candidates=50, trials=16, rollout_depth=2,
        rollout_depth_ms_cap=2500.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def _task(args):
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
    t0 = time.perf_counter()
    ranked = native_rank_search_candidates(view, candidates=50, candidate_pool="equity")
    keys = [_move_key(m) for m in ranked]
    oracle = _oracle(1872100001 + idx).choose(view)
    okey = _move_key(oracle)
    rank = keys.index(okey) + 1 if okey in keys else None
    eq_loss = None
    if oracle.kind == "play" and ranked and str(getattr(ranked[0], "kind", "")) == "play":
        try:
            eq_top = float(equity(view.board, view.rack, ranked[0], lexicon_name=view.lexicon.name))
            eq_or = float(equity(view.board, view.rack, oracle, lexicon_name=view.lexicon.name))
            eq_loss = float(eq_top - eq_or)
        except Exception:
            eq_loss = None
    return {
        "index": idx, "seed": seed, "plies": plies, "stratum": stratum,
        "bag": int(view.bag_count), "invalid": False,
        "oracle_kind": str(oracle.kind), "oracle_rank": rank,
        "shortlist_n": len(ranked), "equity_loss_vs_top1": eq_loss,
        "oracle_ms": (time.perf_counter() - t0) * 1000.0,
    }


def main() -> None:
    lex = _lexicon()
    tasks = []
    counts = {k: 0 for k in QUOTA}
    seed = SEED_START
    idx = 0
    while any(counts[k] < QUOTA[k] for k in QUOTA) and seed < SEED_START + 20000:
        game = Game.new(lex, seed=seed)
        seen = set()
        ply = 0
        while not game.over and ply < 120:
            view = game.public_view()
            st = _stratum(int(view.bag_count))
            if st and st not in seen and counts[st] < QUOTA[st] and len(view.rack) >= 2:
                seen.add(st)
                counts[st] += 1
                tasks.append((idx, int(seed), int(ply), st))
                idx += 1
            game.apply(static_equity_continuation(game))
            ply += 1
        seed += 1
    print("positions:", len(tasks), counts, flush=True)
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_task, t) for t in tasks]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["index"])
    valid = [r for r in rows if not r.get("invalid")]

    def summarize(sub):
        out = {"n": len(sub)}
        for K in KS:
            hit = [r for r in sub if r["oracle_rank"] is not None and r["oracle_rank"] <= K]
            out[f"recall@{K}"] = (len(hit) / len(sub)) if sub else None
            out[f"dropped@{K}"] = len(sub) - len(hit)
        losses = [r["equity_loss_vs_top1"] for r in sub if r["equity_loss_vs_top1"] is not None]
        out["equity_loss_mean_when_dropped_top10"] = (
            float(statistics.fmean(r["equity_loss_vs_top1"] for r in sub
                                  if r["equity_loss_vs_top1"] is not None
                                  and (r["oracle_rank"] is None or r["oracle_rank"] > 10)))
            if any(r["equity_loss_vs_top1"] is not None and (r["oracle_rank"] is None or r["oracle_rank"] > 10) for r in sub)
            else None
        )
        out["equity_loss_mean_all"] = float(statistics.fmean(losses)) if losses else None
        out["oracle_not_in_top50"] = sum(1 for r in sub if r["oracle_rank"] is None)
        out["oracle_exchange_or_pass"] = sum(1 for r in sub if r["oracle_kind"] != "play")
        return out

    result = {
        "schema": "mitsake-m1-recall-audit/v1",
        "oracle": "SearchAgent(candidates=50, trials=16, rollout_depth=2, depth1 champion court otherwise, 5000 ms deadline)",
        "static_ranking": "native_rank_search_candidates(candidates=50, pool=equity) order",
        "overall": summarize(valid),
        "by_stratum": {st: summarize([r for r in valid if r["stratum"] == st]) for st in QUOTA},
        "rows": valid,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
