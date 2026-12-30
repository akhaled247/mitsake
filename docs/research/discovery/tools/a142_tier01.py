"""A142 Tier 0 natural nine-plus extension census (tiered protocol; fresh seeds)."""
from __future__ import annotations

import json
import random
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
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A142_TIER01_RESULTS_2026-12-29.json"

CENSUS_START = 1595000001
CENSUS_GAMES = 1000
STREAM_BASE = 1595100001
TRIGGER_MIN = 20


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _main_run(board, move):
    if move.kind != "play" or not move.placements:
        return [], 0
    cells = [(int(p.row), int(p.col)) for p in move.placements]
    occupied = {(r, c) for r in range(15) for c in range(15) if board.grid[r][c] is not None}
    if len({r for r, _c in cells}) == 1:
        dr, dc = 0, 1
    elif len({c for _r, c in cells}) == 1:
        dr, dc = 1, 0
    else:
        return [], 0
    occ = occupied | set(cells)
    run = [cells[0]]
    r, c = cells[0]
    nr, nc = r + dr, c + dc
    while (nr, nc) in occ:
        run.append((nr, nc))
        nr += dr
        nc += dc
    r, c = cells[0]
    nr, nc = r - dr, c - dc
    while (nr, nc) in occ:
        run.append((nr, nc))
        nr -= dr
        nc -= dc
    through = int(sum(1 for cell in run if cell in occupied))
    return run, through


def _has_long(view):
    for m in native_list_plays(view.board, view.rack, view.lexicon):
        if m.kind != "play" or len(m.placements) != 7:
            continue
        run, _through = _main_run(view.board, m)
        if len(run) >= 9:
            return True
    return False


def _preselected_root(lex, seed, rng):
    actor = rng.randrange(2)
    own_turn = 2 + rng.randrange(6)
    game = Game.new(lex, seed=seed)
    own_seen = 0
    while not game.over:
        view = game.public_view()
        if int(view.player) == actor:
            own_seen += 1
            if own_seen == own_turn:
                return view, actor, own_turn
        game.apply(static_equity_continuation(game))
    return None, actor, own_turn


def _support_feasible_count(view):
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if not support:
        return 0
    floor = int(support[0].score)
    return sum(1 for m in support if int(m.score) >= floor)


def _census_chunk(task):
    start_index, count = task
    lex = _lexicon()
    counts = {"unreached": 0, "bag_lt20": 0, "no_long": 0,
              "no_two_feasible": 0, "opportunity": 0}
    for offset in range(count):
        i = start_index + offset
        seed = CENSUS_START + i
        rng = random.Random(STREAM_BASE + i)
        view, _actor, _turn = _preselected_root(lex, seed, rng)
        if view is None:
            counts["unreached"] += 1
            continue
        if int(view.bag_count) < 20:
            counts["bag_lt20"] += 1
            continue
        if not _has_long(view):
            counts["no_long"] += 1
            continue
        if _support_feasible_count(view) < 2:
            counts["no_two_feasible"] += 1
            continue
        counts["opportunity"] += 1
    return counts


def main():
    t0 = time.perf_counter()
    counts = {"unreached": 0, "bag_lt20": 0, "no_long": 0,
              "no_two_feasible": 0, "opportunity": 0}
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(i, 100) for i in range(0, CENSUS_GAMES, 100)]
        for fut in as_completed([pool.submit(_census_chunk, c) for c in chunks]):
            c = fut.result()
            for k in counts:
                counts[k] += int(c[k])
    passed = bool(counts["opportunity"] >= TRIGGER_MIN)
    result = {
        "schema": "mitsake-a142-tier01/v1",
        "experiment": "A142",
        "tier": "Tier 0",
        "decision": "trigger_passed_tier1_prereg_required" if passed else "blocked_tier0_opportunity_infeasible",
        "tier0": {
            "games": CENSUS_GAMES,
            "seed_band": [CENSUS_START, CENSUS_START + CENSUS_GAMES - 1],
            "stream_base": STREAM_BASE,
            "status_counts": counts,
            "opportunity_count": int(counts["opportunity"]),
            "opportunity_rate": counts["opportunity"] / CENSUS_GAMES,
            "trigger_min": TRIGGER_MIN,
            "trigger_passed": passed,
            "pass": passed,
        },
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
