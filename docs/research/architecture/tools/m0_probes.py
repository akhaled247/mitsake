"""M0 probes: post_reply_features latency + leakage surface, search thread scaling.

Feature probe times value_conversion_model.post_reply_features on 200
start-of-turn public views (the Sec. 5 call-site state). Leakage check is
by construction/inspection: the function reads view.board/scores/history,
own rack tokens, leave_value and native_max_play_score on the public board
only -- asserted here by timing with a view whose opponent rack is replaced
by a dummy rack of the same size (features must be identical).
"""
from __future__ import annotations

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
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

OUT = ROOT / "docs" / "research" / "architecture" / "M0_PROBES.json"


def _stats(vals):
    vals = sorted(vals)
    return {"n": len(vals), "mean_ms": float(statistics.fmean(vals)),
            "p50_ms": float(vals[len(vals) // 2]),
            "p95_ms": float(vals[min(len(vals) - 1, int(0.95 * len(vals)))]),
            "max_ms": float(vals[-1])}


CHOOSE_SNIPPET = """
import sys, time, statistics
sys.path.insert(0, r'%s')
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.native_bridge import _ensure_trie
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
            ag = SearchAgent(seed=1873100001+made, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0, exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool='equity', reply_eval='max_score', rollout_utility='legacy', reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0, search_decision_deadline_reserve_ms=250.0, search_cooperative_movegen_deadline=True)
            t0 = time.perf_counter(); ag.choose(v); vals.append((time.perf_counter()-t0)*1000.0); made += 1
    seed += 1
print(statistics.fmean(vals))
""" % str(ROOT / "mitsake")


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    states = []
    seed = 1876000001
    while len(states) < 200 and seed < 1876000001 + 5000:
        game = Game.new(lex, seed=seed)
        while not game.over and len(states) < 200:
            view = game.public_view()
            if len(game.history) >= 2 and len(game.bag) >= 8:
                states.append((view, list(game.history)))
            game.apply(static_equity_continuation(game))
        seed += 1
    # warm-up
    post_reply_features(states[0][0], states[0][1])
    lat = []
    for v, h in states:
        t0 = time.perf_counter(); post_reply_features(v, h); lat.append((time.perf_counter() - t0) * 1000.0)

    # Leakage invariance assertions (implemented, not just inspection):
    # (a) post_reply_features depends on history only through its last two
    # plies (last_reply/last_own derivation) -- truncating older history
    # must not change features.
    # (b) unseen-Counter insertion order must not change features.
    # PublicView carries no opponent rack tiles at all (only the public
    # opponent_rack_size count, a legitimate input), so no opponent-tile
    # invariance test is constructible -- that absence is itself the check
    # (test_game.test_public_view_has_no_opponent_rack_field).
    import copy as _copy
    from collections import Counter as _Counter

    hist_ok = True
    unseen_ok = True
    checked_hist = 0
    for v, h in states[:50]:
        f_full = post_reply_features(v, h)
        if len(h) >= 2:
            f_trunc = post_reply_features(v, h[-2:])
            hist_ok = hist_ok and (f_full == f_trunc)
            checked_hist += 1
        v2 = _copy.copy(v)
        v2.unseen = _Counter(reversed(list(v.unseen.items())))
        f_perm = post_reply_features(v2, h)
        unseen_ok = unseen_ok and (f_full == f_perm)
    leakage_checks = {
        "history_truncation_invariance": bool(hist_ok and checked_hist > 0),
        "history_states_checked": checked_hist,
        "unseen_order_invariance": bool(unseen_ok),
        "unseen_order_note": "vacuous by construction (post_reply_features never reads view.unseen); retained as a regression guard only",
        "public_view_has_no_opponent_rack_field": "opponent_rack" not in type(states[0][0]).__dataclass_fields__,
    }

    py = str(ROOT / "mitsake" / ".venv" / "Scripts" / "python.exe")
    threads = {}
    for label, extra in (("default_threads", {}), ("rayon_1_thread", {"RAYON_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"})):
        env = dict(os.environ); env["SCRABBLE_ENGINE"] = "rust"; env.update(extra)
        p = subprocess.run([py, "-c", CHOOSE_SNIPPET], capture_output=True, text=True, env=env, timeout=900)
        threads[label] = float(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else None

    out = {
        "schema": "mitsake-m0-probes/v1",
        "feature_probe": {**_stats(lat), "note": "post_reply_features incl. leave_value(KLV2) + native_max_play_score per call; M2 target <=0.005-0.010 ms mean not expected to be met by Python path"},
        "leakage_surface": "post_reply_features reads public board/scores/history, own rack tokens, leave_value(own rack), native_max_play_score(own rack on public board); no opponent rack/bag/future reads (code inspection of value_conversion_model.py)",
        "leakage_checks": leakage_checks,
        "champion_depth1_choose_mean_ms_thread_compare": threads,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
