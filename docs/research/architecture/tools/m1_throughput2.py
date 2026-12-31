"""M-1 throughput addendum: peak RSS, K=1 movegen proxy, depth-2 sims/s, 1-thread.

- Peak working set via Win32 GetProcessMemoryInfo (PeakWorkingSetSize).
- native_rank_search_candidates(candidates=1) latency as movegen+minimal
  scoring proxy (still includes ranking of the generated set internally;
  returned moves/s at K=1 is a lower bound, labelled as such).
- Depth-2 SearchAgent chooses (candidates=12, trials=8) on a subset:
  simulations/s from last_stats.simulations and wall time.
- rank50 latency in a subprocess with RAYON_NUM_THREADS=1 vs default.
"""
from __future__ import annotations

import ctypes
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402

OUT = ROOT / "docs" / "research" / "architecture" / "M1_THROUGHPUT2.json"
N_POS = 40


def _peak_rss_mb():
    # psutil is not installed in the venv and the psapi call fails on this
    # host; PowerShell PeakWorkingSet64 of this process is the fallback.
    import subprocess as _sp
    r = _sp.run(
        ["powershell", "-NoProfile", "-Command",
         f"(Get-Process -Id {os.getpid()}).PeakWorkingSet64"],
        capture_output=True, text=True, timeout=60,
    )
    try:
        return float(r.stdout.strip()) / 1e6
    except Exception:
        return None


def _stats(vals):
    vals = sorted(vals)
    if not vals:
        return None
    return {"n": len(vals), "mean_ms": float(statistics.fmean(vals)),
            "p50_ms": float(vals[len(vals) // 2]), "max_ms": float(vals[-1])}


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


def _views(lex, n, seed0):
    out = []
    seed = seed0
    while len(out) < n and seed < seed0 + 5000:
        game = Game.new(lex, seed=seed)
        plies = (3, 5, 7, 9, 11, 13)[len(out) % 6]
        ok = True
        for _ in range(plies):
            if game.over:
                ok = False
                break
            game.apply(static_equity_continuation(game))
        if ok and not game.over:
            v = game.public_view()
            if int(v.bag_count) >= 20 and int(v.opponent_rack_size) > 0:
                out.append(v)
        seed += 1
    return out


THREAD_SNIPPET = """
import sys, time, statistics
sys.path.insert(0, r'%s')
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates
from scrabble_engine.terminal_rollout import static_equity_continuation
lex = get_cached_lexicon(str(default_lexicon_path())); _ensure_trie(lex); ensure_rust_klv2(lex.name)
vals = []
seed = 1873000001
made = 0
while made < 30:
    g = Game.new(lex, seed=seed)
    for _ in range((3,5,7,9,11,13)[made %% 6]):
        if g.over: break
        g.apply(static_equity_continuation(g))
    if not g.over:
        v = g.public_view()
        if int(v.bag_count) >= 20:
            t0 = time.perf_counter(); native_rank_search_candidates(v, candidates=50, candidate_pool='equity'); vals.append((time.perf_counter()-t0)*1000.0); made += 1
    seed += 1
print(statistics.fmean(vals))
""" % str(ROOT / "mitsake")


def _thread_timing():
    res = {}
    py = str(ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe")
    for label, extra in (("default_threads", {}), ("rayon_1_thread", {"RAYON_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"})):
        env = dict(os.environ)
        env["SCRABBLE_ENGINE"] = "rust"
        env.update(extra)
        p = subprocess.run([py, "-c", THREAD_SNIPPET], capture_output=True, text=True, env=env, timeout=600)
        res[label] = float(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else None
    return res


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    views = _views(lex, N_POS, 1873000001)
    # warm-up (excluded)
    native_rank_search_candidates(views[0], candidates=1, candidate_pool="equity")
    k1_ms = []
    for v in views:
        t0 = time.perf_counter(); native_rank_search_candidates(v, candidates=1, candidate_pool="equity"); k1_ms.append((time.perf_counter() - t0) * 1000.0)
    sims = []
    deep_ms = []
    for i, v in enumerate(views[:15]):
        ag = _champion(1873200001 + i, depth=2, candidates=12, trials=8)
        t0 = time.perf_counter(); ag.choose(v); el = (time.perf_counter() - t0) * 1000.0
        deep_ms.append(el)
        st = ag.last_stats
        n_sim = int(getattr(st, "simulations", 0) or 0) if st is not None else 0
        if el > 0 and n_sim > 0:
            sims.append(n_sim / (el / 1000.0))
    out = {
        "schema": "mitsake-m1-throughput-addendum/v1",
        "positions": len(views),
        "peak_rss_mb": _peak_rss_mb(),
        "rank_candidates1_proxy": {**_stats(k1_ms), "note": "K=1 rank call still generates+scores internally; returned-moves/s is a lower-bound proxy, not pure movegen"},
        "depth2_choose_subset": _stats(deep_ms),
        "depth2_simulations_per_s_from_stats": (
            {"mean": float(statistics.fmean(sims)), "values": [float(x) for x in sims]} if sims else None
        ),
        "rank50_mean_ms_thread_compare": _thread_timing(),
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
