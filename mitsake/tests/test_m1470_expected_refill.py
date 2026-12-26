"""M1470 expected-refill leave utility tests."""
from __future__ import annotations

from collections import Counter

import pytest

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m1470_expected_refill import (
    _expected_refill_leave,
    install_expected_refill_leave,
    restore_expected_refill_leave,
)
import scrabble_engine.agents as agents_mod


def _fixture():
    pytest.importorskip("scrabble_native")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=914710002)
    greedy = GreedyAgent()
    for _ in range(3):
        if game.over:
            break
        game.apply(greedy.choose(game.public_view()))
    raw = game.public_view()
    unseen = Counter({k: raw.unseen[k] for k in sorted(raw.unseen)})
    return raw.__class__(
        board=raw.board, rack=raw.rack, unseen=unseen,
        opponent_rack_size=raw.opponent_rack_size, bag_count=raw.bag_count,
        scores=raw.scores, player=raw.player, lexicon=raw.lexicon,
        endgame_mode=raw.endgame_mode, consecutive_zeros=raw.consecutive_zeros,
    )


def _agent(seed):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def _key(move):
    return (move.kind, tuple(move.placements), move.exchange)


def test_expected_refill_is_deterministic_and_removeable():
    view = _fixture()
    agent_seed = 914710002 ^ 0xA1470
    control = _agent(agent_seed).choose(view)
    original_trial = agents_mod._rollout_trial_value
    original_eligible = agents_mod.SearchAgent._rust_rollout_eligible
    try:
        install_expected_refill_leave()
        install_expected_refill_leave()
        assert agents_mod._rollout_trial_value is not original_trial
        assert agents_mod.SearchAgent._rust_rollout_eligible is not original_eligible
        first = _agent(agent_seed).choose(view)
        second = _agent(agent_seed).choose(view)
        assert _key(first) == _key(second)
        assert _key(first) != _key(control)
    finally:
        restore_expected_refill_leave()
        restore_expected_refill_leave()
    assert agents_mod._rollout_trial_value is original_trial
    assert agents_mod.SearchAgent._rust_rollout_eligible is original_eligible
    again = _agent(agent_seed).choose(view)
    assert _key(again) == _key(control)


def test_expected_refill_bag_empty_matches_current_leave():
    pytest.importorskip("scrabble_native")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=914710003)
    greedy = GreedyAgent()
    for _ in range(3):
        game.apply(greedy.choose(game.public_view()))
    raw = game.public_view()
    # Use an ordinary play move from the public view; only the formula is tested.
    from scrabble_engine.moves import generate_plays
    plays = generate_plays(raw.board, raw.rack, raw.lexicon)
    if not plays:
        pytest.skip("fixture has no play")
    move = plays[0]
    # Nonempty bag path must be deterministic; a zero-bag synthetic branch is
    # covered by checking the leave fallback under no unseen tiles.
    first = _expected_refill_leave(raw, move, [])
    second = _expected_refill_leave(raw, move, [])
    assert first == second
    bag_empty = raw.__class__(
        board=raw.board, rack=raw.rack, unseen=Counter(),
        opponent_rack_size=raw.opponent_rack_size, bag_count=0,
        scores=raw.scores, player=raw.player, lexicon=raw.lexicon,
        endgame_mode=raw.endgame_mode, consecutive_zeros=raw.consecutive_zeros,
    )
    expected = leave_value(
        remaining_letters(raw.rack, move.placements),
        lexicon_name=raw.lexicon.name,
    )
    assert _expected_refill_leave(bag_empty, move, []) == expected
