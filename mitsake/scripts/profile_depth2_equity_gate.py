"""M-95 micro-bench: depth-2 vs equity-gap gate on EX-166 opening fixture."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENING = AI_VAULT_ROOT / "experiments/sample_opening.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, _equity_gap_top2
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scrabble_engine.agents import _rank_search_candidates


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game: Game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(plays, view, candidates=8, candidate_pool="equity_score_union")
    gap = _equity_gap_top2(view, ranked)
    kwargs = dict(
        seed=20263241,
        candidates=8,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
        exact_endgame=False,
    )
    full = SearchAgent(**kwargs)
    gated = SearchAgent(**kwargs, depth2_equity_gap_max=max(0.0, gap - 1.0))
    full.choose(view)
    gated.choose(view)
    assert full.last_stats and gated.last_stats
    out = {
        "equity_gap_top2": gap,
        "full_depth2_ms": full.last_stats.rollout_elapsed_ms,
        "gated_depth1_ms": gated.last_stats.rollout_elapsed_ms,
        "full_cap_hit": full.last_stats.depth2_cap_hit,
        "gated_equity_gated": gated.last_stats.depth2_equity_gated,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
