"""M-1 baseline throughput measurement (single process, Ryzen target host).

Times, on fixed static-prefix positions: native static ranking at
candidates=6 and candidates=50 (movegen+ranking latency, legal moves/s),
native_best_play (max-score reply latency), champion depth-1 court choose
latency (search latency/move), and a depth-2 choose on a subset as the
2-ply proxy. Memory: peak private working set of this process when
psutil is available, else null. No network.
"""
from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402

OUT = ROOT / "docs" / "research" / "architecture" / "M1_THROUGHPUT.json"
N_POS = 60
N_DEEP = 15


def _stats(vals):
    vals = sorted(vals)
    if not vals:
        return None
    def pct(q):
        return float(vals[min(len(vals) - 1, int(q * len(vals)))])
    return {
        "n": len(vals), "mean_ms": float(statistics.fmean(vals)),
        "p50_ms": pct(0.50), "p95_ms": pct(0.95), "max_ms": float(vals[-1]),
        "per_s": float(1000.0 / statistics.fmean(vals)) if statistics.fmean(vals) > 0 else None,
    }


def _champion(seed, depth=1, candidates=6, trials=4):
    return SearchAgent(
        seed=seed, candidates=candidates, trials=trials, rollout_depth=depth,
        rollout_depth_ms_cap=2500.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    views = []
    seed = 1873000001
    while len(views) < N_POS and seed < 1873000001 + 5000:
        game = Game.new(lex, seed=seed)
        plies = (3, 5, 7, 9, 11, 13)[len(views) % 6]
        ok = True
        for _ in range(plies):
            if game.over:
                ok = False
                break
            game.apply(static_equity_continuation(game))
        if ok and not game.over:
            v = game.public_view()
            if int(v.bag_count) >= 20 and int(v.opponent_rack_size) > 0:
                views.append(v)
        seed += 1

    rank6_ms, rank50_ms, best_ms = [], [], []
    legal6 = legal50 = 0
    for v in views:
        t0 = time.perf_counter(); r6 = native_rank_search_candidates(v, candidates=6, candidate_pool="equity"); rank6_ms.append((time.perf_counter() - t0) * 1000.0)
        legal6 += len(r6)
        t0 = time.perf_counter(); r50 = native_rank_search_candidates(v, candidates=50, candidate_pool="equity"); rank50_ms.append((time.perf_counter() - t0) * 1000.0)
        legal50 += len(r50)
        t0 = time.perf_counter(); native_best_play(v.board, v.rack, v.lexicon); best_ms.append((time.perf_counter() - t0) * 1000.0)

    champ_ms = []
    for i, v in enumerate(views):
        t0 = time.perf_counter(); _champion(1873100001 + i).choose(v); champ_ms.append((time.perf_counter() - t0) * 1000.0)

    deep_ms = []
    for i, v in enumerate(views[:N_DEEP]):
        t0 = time.perf_counter(); _champion(1873200001 + i, depth=2, candidates=12, trials=8).choose(v); deep_ms.append((time.perf_counter() - t0) * 1000.0)

    peak_mb = None
    try:
        import psutil
        peak_mb = float(psutil.Process().memory_info().rss / 1e6)
    except Exception:
        peak_mb = None

    out = {
        "schema": "mitsake-m1-throughput/v1",
        "positions": len(views),
        "platform_threading": "single Python process; native calls in-process (panel-standard 5s/250ms champion court config)",
        "rank_candidates6": {**_stats(rank6_ms), "legal_moves_per_s": float(legal6 / (sum(rank6_ms) / 1000.0)) if rank6_ms else None, "mean_returned": float(legal6 / len(rank6_ms)) if rank6_ms else None},
        "rank_candidates50": {**_stats(rank50_ms), "legal_moves_per_s": float(legal50 / (sum(rank50_ms) / 1000.0)) if rank50_ms else None, "mean_returned": float(legal50 / len(rank50_ms)) if rank50_ms else None},
        "native_best_play": _stats(best_ms),
        "champion_depth1_choose": _stats(champ_ms),
        "champion_depth2_choose_subset": _stats(deep_ms),
        "process_rss_mb_current": peak_mb,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
