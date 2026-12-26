"""M1462 canonical unseen order invariance tests."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace

import pytest

import scrabble_engine.agents as agents_mod
import scrabble_engine.native_bridge as native_bridge
from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m1462_canonical_unseen import (
    install_canonical_unseen,
    restore_original_unseen,
)
from scrabble_engine.moves import notation


def _fixture():
    pytest.importorskip("scrabble_native")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=6)
    greedy = GreedyAgent()
    for _ in range(3):
        game.apply(greedy.choose(game.public_view()))
    live = game.public_view()
    sorted_unseen = Counter({key: value for key, value in sorted(live.unseen.items())})
    sorted_view = replace(live, unseen=sorted_unseen)
    return live, sorted_view


def _agent(seed=61):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def test_fixture_exhibits_order_dependence_and_canonical_patch_removes_it():
    live, sorted_view = _fixture()
    assert list(live.unseen.items()) != list(sorted_view.unseen.items())
    live_move = _agent().choose(live)
    sorted_move = _agent().choose(sorted_view)
    assert notation(live.board, live_move) != notation(live.board, sorted_move)

    original_native = native_bridge.native_search_choose
    original_sample = agents_mod._sample_tiles
    try:
        install_canonical_unseen()
        install_canonical_unseen()
        assert native_bridge.native_search_choose is not original_native
        assert agents_mod._sample_tiles is not original_sample
        patched_live = _agent().choose(live)
        patched_sorted = _agent().choose(sorted_view)
        assert notation(live.board, patched_live) == notation(live.board, patched_sorted)
    finally:
        restore_original_unseen()
        restore_original_unseen()
    assert native_bridge.native_search_choose is original_native
    assert agents_mod._sample_tiles is original_sample
    # Default behavior after restore remains the original live-vs-sorted mapping.
    assert notation(live.board, _agent().choose(live)) == notation(live.board, live_move)
    assert notation(live.board, _agent().choose(sorted_view)) == notation(live.board, sorted_move)
