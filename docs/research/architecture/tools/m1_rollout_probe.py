"""M1 rollout-cost probe v2 (backs the M1 label budget).

Start states: phase-stratified public views (first position per bag
stratum per game: opening bag>70, midgame 21-70, pre-endgame 8-20,
late bag<8) from static-equity prefixes, 15 positions/stratum.
Warm-up finishes are discarded. Finish-only vs construct+finish are
measured in randomized order per trial to remove order bias.
"""
from __future__ import annotations

import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

OUT = ROOT / "docs" / "research" / "architecture" / "M1_ROLLOUT_PROBE.json"
PER_STRATUM = 15
WORLDS = 4


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _stratum(bag):
    if bag > 70:
        return "opening"
    if bag >= 21:
        return "midgame"
    if bag >= 8:
        return "preendgame_8_20"
    return "late_lt8"


def _stats(vals):
    vals = sorted(vals)
    return {"n": len(vals), "mean_ms": float(statistics.fmean(vals)),
            "p50_ms": float(vals[len(vals) // 2]),
            "p95_ms": float(vals[min(len(vals) - 1, int(0.95 * len(vals)))]),
            "max_ms": float(vals[-1])}


def main() -> None:
    lex = _lexicon()
    views = []  # (stratum, view)
    counts = {}
    seed = 1877000001
    while len(views) < 4 * PER_STRATUM and seed < 1877000001 + 20000:
        game = Game.new(lex, seed=seed)
        seen = set()
        while not game.over:
            v = game.public_view()
            st = _stratum(int(v.bag_count))
            if st not in seen and counts.get(st, 0) < PER_STRATUM:
                seen.add(st)
                counts[st] = counts.get(st, 0) + 1
                views.append((st, v))
            game.apply(static_equity_continuation(game))
        seed += 1
    # warm-up (discarded)
    for i in range(10):
        g = make_public_world(views[i % len(views)][1], 1877100001 + i)
        finish_terminal_world(g)
    rng = random.Random(1877200001)
    finish_ms, total_ms = [], []
    by_stratum = {}
    for i, (st, v) in enumerate(views):
        for w in range(WORLDS):
            ws = 1877100001 + i * WORLDS + w
            order = ["finish", "total"] if rng.random() < 0.5 else ["total", "finish"]
            rec = {}
            for kind in order:
                if kind == "finish":
                    g = make_public_world(v, ws)
                    t0 = time.perf_counter(); finish_terminal_world(g); rec["finish"] = (time.perf_counter() - t0) * 1000.0
                else:
                    t0 = time.perf_counter()
                    g2 = make_public_world(v, ws)
                    finish_terminal_world(g2)
                    rec["total"] = (time.perf_counter() - t0) * 1000.0
            finish_ms.append(rec["finish"]); total_ms.append(rec["total"])
            by_stratum.setdefault(st, []).append(rec["finish"])
    pos_by_stratum = {}
    for st, _v in views:
        pos_by_stratum[st] = pos_by_stratum.get(st, 0) + 1
    out = {
        "schema": "mitsake-m1-rollout-probe/v2",
        "positions": len(views),
        "positions_by_stratum": pos_by_stratum,
        "finishes_by_stratum": {k: len(v) for k, v in by_stratum.items()},
        "worlds_per_position": WORLDS,
        "warmup_finishes_discarded": 10,
        "order_randomized": True,
        "finish_only": _stats(finish_ms),
        "construct_plus_finish": _stats(total_ms),
        "finish_only_by_stratum_mean_ms": {k: float(statistics.fmean(v)) for k, v in sorted(by_stratum.items())},
        "note": "start states are phase-stratified public views from static-equity prefixes; budget rate uses max(finish-only, construct+finish) means",
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
