"""Local EX-225 integration check, never a strength panel."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mitsake"))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon


def main() -> None:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=20264006)
    agent = SearchAgent(
        seed=20264006, candidates=2, trials=1, rollout_depth=2,
        rollout_depth_ms_cap=200, candidate_pool="equity_score_union",
        depth2_transition="legal_state",
    )
    move = agent.choose(game.public_view(game.turn))
    assert move is not None
    game.apply(move)
    assert game.scores[0] == move.score
    game.assert_tile_invariant()
    assert agent.last_stats is not None
    print(f"legal_state opening move {move.main_word} {move.score}; cap={agent.last_stats.depth2_cap_hit}")
    capped = SearchAgent(
        seed=20264006, candidates=2, trials=1, rollout_depth=2,
        rollout_depth_ms_cap=0, candidate_pool="equity_score_union",
        depth2_transition="legal_state",
    )
    capped_move = capped.choose(Game.new(lex, seed=20264006).public_view(0))
    assert capped_move is not None
    assert capped.last_stats is not None and capped.last_stats.depth2_cap_hit
    assert capped.last_stats.depth2_trials_fallback_depth1 > 0
    print(f"legal_state cap fallback {capped_move.main_word} {capped_move.score}")


if __name__ == "__main__":
    main()
