"""M-1 direct movegen measurement via native_list_plays / _gaddag.

Times the pure legal-move generation entry points on 60 static-prefix
positions: moves returned per call, latency mean/p50/p95/max, and
legal moves/s. Single process, warm-up call excluded from stats.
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
from scrabble_engine.native_bridge import _ensure_trie, native_list_plays, native_list_plays_gaddag  # noqa: E402
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402

OUT = ROOT / "docs" / "research" / "architecture" / "M1_MOVEGEN.json"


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
    seed = 1873000001
    while len(views) < 60 and seed < 1873000001 + 5000:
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
    # warm-up
    native_list_plays(views[0].board, views[0].rack, views[0].lexicon)
    try:
        native_list_plays_gaddag(views[0].board, views[0].rack, views[0].lexicon)
        has_gaddag = True
    except Exception:
        has_gaddag = False

    plain_ms, plain_n = [], []
    gad_ms, gad_n = [], []
    for v in views:
        t0 = time.perf_counter(); moves = native_list_plays(v.board, v.rack, v.lexicon); plain_ms.append((time.perf_counter() - t0) * 1000.0); plain_n.append(len(moves))
        if has_gaddag:
            t0 = time.perf_counter(); gmoves = native_list_plays_gaddag(v.board, v.rack, v.lexicon); gad_ms.append((time.perf_counter() - t0) * 1000.0); gad_n.append(len(gmoves))

    def block(ms, ns):
        if not ms:
            return None
        total_s = sum(ms) / 1000.0
        return {**_stats(ms), "mean_legal_moves": float(statistics.fmean(ns)),
                "legal_moves_per_s": float(sum(ns) / total_s) if total_s else None}

    out = {
        "schema": "mitsake-m1-movegen/v1",
        "positions": len(views),
        "native_list_plays": block(plain_ms, plain_n),
        "native_list_plays_gaddag": block(gad_ms, gad_n) if has_gaddag else None,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
