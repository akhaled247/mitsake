"""M-224: microbenchmark rust movegen primitives for depth-4 feasibility math."""


from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.repo_layout import AI_VAULT_ROOT

import scrabble_native
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks
from scrabble_engine.moves import _rack_counts
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def main() -> int:
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    _ensure_trie(view.lexicon)

    board = pack_board_cells(view.board)
    rack = _rack_counts(view.rack)
    masks = pack_cross_masks(view.board, view.lexicon)

    n = 200
    started = time.perf_counter()
    for _ in range(n):
        scrabble_native.best_play(board, rack, masks)
    best_ms = (time.perf_counter() - started) * 1000.0 / n

    started = time.perf_counter()
    for _ in range(n):
        pack_cross_masks(view.board, view.lexicon)
    mask_ms = (time.perf_counter() - started) * 1000.0 / n

    started = time.perf_counter()
    for _ in range(n):
        scrabble_native.max_play_score(board, rack, masks)
    max_ms = (time.perf_counter() - started) * 1000.0 / n

    out = {
        "fixture": "sample_opening after one greedy opening",
        "position": "midgame-equivalent",
        "best_play_ms": round(best_ms, 3),
        "max_play_score_ms": round(max_ms, 3),
        "pack_cross_masks_ms": round(mask_ms, 3),
        "trials_per_decision_baseline": 96,
        "gens_per_trial_depth2": 2,
        "implied_full_gen_budget_ms_per_decision": round(96 * 2 * best_ms, 1),
        "depth4_gens_per_trial": 4,
        "depth4_budget_ms_naive": round(96 * 4 * best_ms, 1),
        "depth4_feasible_trials_at_900ms": (
            round(900 / (4 * best_ms)) if best_ms > 0 else None
        ),
    }
    import json

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())