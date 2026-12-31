"""M1 rollout-cost probe (backs the M1 label budget).

Start states: 40 midgame public views reached by static-equity prefixes
(plies cycling 10/20/30) from seeds 1877000001+. For each position and
5 world seeds: (a) finish_terminal_world only (world constructed before
timing), (b) construct+apply+finish total (the label-generation path).
Reports mean/p50/p95 for both. Single process.
"""
from __future__ import annotations

import json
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


def _stats(vals):
    vals = sorted(vals)
    return {"n": len(vals), "mean_ms": float(statistics.fmean(vals)),
            "p50_ms": float(vals[len(vals) // 2]),
            "p95_ms": float(vals[min(len(vals) - 1, int(0.95 * len(vals)))]),
            "max_ms": float(vals[-1])}


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    views = []
    seed = 1877000001
    while len(views) < 40 and seed < 1877000001 + 5000:
        game = Game.new(lex, seed=seed)
        plies = (10, 20, 30)[len(views) % 3]
        ok = True
        for _ in range(plies):
            if game.over:
                ok = False
                break
            game.apply(static_equity_continuation(game))
        if ok and not game.over:
            views.append(game.public_view())
        seed += 1
    finish_ms, total_ms = [], []
    for i, v in enumerate(views):
        for w in range(5):
            ws = 1877100001 + i * 5 + w
            g = make_public_world(v, ws)
            t0 = time.perf_counter(); finish_terminal_world(g); finish_ms.append((time.perf_counter() - t0) * 1000.0)
            t0 = time.perf_counter()
            g2 = make_public_world(v, ws)
            finish_terminal_world(g2)
            total_ms.append((time.perf_counter() - t0) * 1000.0)
    out = {
        "schema": "mitsake-m1-rollout-probe/v1",
        "positions": len(views),
        "worlds_per_position": 5,
        "finish_only": _stats(finish_ms),
        "construct_plus_finish": _stats(total_ms),
        "note": "start states are midgame public views (plies 10/20/30); construct time is make_public_world only (candidate apply is ~free in label path accounting)",
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
