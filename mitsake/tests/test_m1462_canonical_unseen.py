"""Canonical public unseen-information invariance tests (M1461/M1462/FOUND-INFO-01)."""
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
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.moves import notation


def _fixture():
    pytest.importorskip("scrabble_native")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=6)
    greedy = GreedyAgent()
    for _ in range(3):
        game.apply(greedy.choose(game.public_view()))
    player = game.turn
    opponent = 1 - player
    live = game.public_view(player)
    sorted_unseen = Counter({key: value for key, value in sorted(live.unseen.items())})
    sorted_view = replace(live, unseen=sorted_unseen)

    permuted_game = Game.from_dict(game.to_dict(), lex)
    hidden = permuted_game.racks[opponent] + permuted_game.bag
    rack_size = len(permuted_game.racks[opponent])
    rotated = hidden[1:] + hidden[:1]
    permuted_game.racks[opponent] = rotated[:rack_size]
    permuted_game.bag = rotated[rack_size:]
    permuted_game.assert_tile_invariant()
    assert (
        [tile.token() for tile in permuted_game.racks[opponent]]
        + [tile.token() for tile in permuted_game.bag]
        != [tile.token() for tile in game.racks[opponent]]
        + [tile.token() for tile in game.bag]
    )
    return live, sorted_view, permuted_game.public_view(player)


def _agent(seed=61):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def test_public_view_is_canonical_and_hidden_permutation_invariant():
    live, sorted_view, permuted_view = _fixture()
    assert list(live.unseen.items()) == sorted(live.unseen.items())
    assert serialize_view(live) == serialize_view(sorted_view)
    assert serialize_view(live) == serialize_view(permuted_view)
    assert list(permuted_view.unseen.items()) == list(live.unseen.items())
    live_move = _agent().choose(live)
    assert notation(live.board, live_move) == notation(live.board, _agent().choose(sorted_view))
    assert notation(live.board, live_move) == notation(live.board, _agent().choose(permuted_view))


def test_canonical_installer_is_idempotent_and_restores_boundaries():
    pytest.importorskip("scrabble_native")
    live, sorted_view, _ = _fixture()
    original_native = native_bridge.native_search_choose
    original_depth2 = native_bridge.native_search_choose_depth2
    original_sample = agents_mod._sample_tiles
    try:
        install_canonical_unseen()
        install_canonical_unseen()
        assert native_bridge.native_search_choose is not original_native
        assert native_bridge.native_search_choose_depth2 is not original_depth2
        assert agents_mod._sample_tiles is not original_sample
        patched_live = _agent().choose(live)
        patched_sorted = _agent().choose(sorted_view)
        assert notation(live.board, patched_live) == notation(live.board, patched_sorted)
    finally:
        restore_original_unseen()
        restore_original_unseen()
    assert native_bridge.native_search_choose is original_native
    assert native_bridge.native_search_choose_depth2 is original_depth2
    assert agents_mod._sample_tiles is original_sample
