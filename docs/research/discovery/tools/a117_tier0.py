"""A117 Tier 0 dual-blank opportunity census (tiered protocol; fresh seeds)."""
from __future__ import annotations

import json
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A117_TIER0_RESULTS_2026-12-29.json"

GAME_START = 1488000001
GAMES = 1000
STREAM_BASE = 1488100001
TRIGGER_MIN = 20


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _chunk(task):
    start_index, count = task
    lex = _lexicon()
    rows = []
    counts = {"unreached": 0, "bag_lt20": 0, "not_both_blanks": 0,
              "no_two_feasible": 0, "opportunity": 0}
    for offset in range(count):
        i = start_index + offset
        seed = GAME_START + i
        rng = random.Random(STREAM_BASE + i)
        actor = rng.randrange(2)
        own_turn = 2 + rng.randrange(6)
        game = Game.new(lex, seed=seed)
        own_seen = 0
        status = "unreached"
        record = None
        while not game.over:
            view = game.public_view()
            if int(view.player) == actor:
                own_seen += 1
                if own_seen == own_turn:
                    if int(view.bag_count) < 20:
                        status = "bag_lt20"
                    else:
                        blanks = sum(1 for t in view.rack if t.is_blank)
                        support = [
                            m for m in native_rank_search_candidates(
                                view, candidates=6, candidate_pool="equity"
                            )
                            if m.kind == "play"
                        ]
                        feasible = (
                            len([m for m in support if int(m.score) >= int(support[0].score)])
                            if support else 0
                        )
                        if blanks < 2:
                            status = "not_both_blanks"
                        elif feasible < 2:
                            status = "no_two_feasible"
                        else:
                            status = "opportunity"
                            record = {
                                "game_index": int(i), "game_seed": int(seed),
                                "actor": int(actor), "own_turn": int(own_turn),
                                "bag_count": int(view.bag_count),
                                "support_count": int(len(support)),
                                "feasible_count": int(feasible),
                                "root_margin": int(view.scores[actor] - view.scores[1 - actor]),
                            }
                    break
            game.apply(static_equity_continuation(game))
        counts[status] += 1
        if record is not None:
            rows.append(record)
    return counts, rows


def main():
    t0 = time.perf_counter()
    chunks = [(i, 100) for i in range(0, GAMES, 100)]
    counts = {"unreached": 0, "bag_lt20": 0, "not_both_blanks": 0,
              "no_two_feasible": 0, "opportunity": 0}
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_chunk, c) for c in chunks]):
            c, r = fut.result()
            for k in counts:
                counts[k] += int(c[k])
            rows.extend(r)
    rows.sort(key=lambda r: r["game_index"])
    trigger = bool(counts["opportunity"] >= TRIGGER_MIN)
    result = {
        "schema": "mitsake-a117-tier0-census/v1",
        "experiment": "A117",
        "tier": "Tier 0",
        "decision": "advance_tier1" if trigger else "blocked_tier0_opportunity_infeasible",
        "games": GAMES,
        "seed_band": [GAME_START, GAME_START + GAMES - 1],
        "stream_base": STREAM_BASE,
        "status_counts": counts,
        "opportunity_count": int(counts["opportunity"]),
        "opportunity_rate": counts["opportunity"] / GAMES,
        "trigger_min": TRIGGER_MIN,
        "trigger_passed": trigger,
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
