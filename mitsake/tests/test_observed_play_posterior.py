from __future__ import annotations

import random
from collections import Counter

from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import RackPosterior, update_rack_posterior
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile


def _transition_views():
    lexicon = Lexicon(["AT", "CAT", "CATS", "AS", "TA"])
    prior_board = Board()
    prior_board.place(7, 7, Tile("C"))
    previous = PublicView(
        board=prior_board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"S": 1, "E": 1, "R": 1, "Q": 2, "O": 1}),
        opponent_rack_size=2,
        bag_count=4,
        scores=(20, 15),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    own_move = Move(
        kind="play",
        placements=(Placement(7, 8, "A"), Placement(7, 9, "T")),
    )
    current_board = prior_board.copy()
    for placement in own_move.placements:
        current_board.place(placement.row, placement.col, Tile(placement.letter))
    current_board.place(7, 10, Tile("S"))
    current = PublicView(
        board=current_board,
        rack=(Tile("Q"), Tile("Q")),
        unseen=Counter({"E": 1, "R": 1, "O": 1}),
        opponent_rack_size=2,
        bag_count=1,
        scores=(44, 21),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    return previous, own_move, current


def test_posterior_conditions_on_observed_play_and_samples_residual_refill():
    previous, own_move, current = _transition_views()
    posterior = update_rack_posterior(
        previous, own_move, current, rng=random.Random(222), particle_budget=256
    )
    assert posterior.updated
    assert posterior.particle_count == 256
    assert posterior.effective_sample_size > 0
    assert abs(sum(weight for _, weight in posterior.particles) - 1.0) < 1e-9
    for rack, weight in posterior.particles:
        assert weight > 0
        assert len(rack) == current.opponent_rack_size
        need = Counter(rack)
        assert all(count <= current.unseen[token] for token, count in need.items())


def test_posterior_falls_back_when_public_unseen_transition_is_inconsistent():
    previous, own_move, current = _transition_views()
    current.unseen["Z"] += 1
    posterior = update_rack_posterior(
        previous, own_move, current, rng=random.Random(222), particle_budget=16
    )
    assert not posterior.updated
    assert posterior.fallback_reason == "unseen_transition_mismatch"


def test_rust_depth2_accepts_weighted_posterior_racks():
    import pytest

    pytest.importorskip("scrabble_native")
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.native_bridge import native_search_choose_depth2

    _, _, current = _transition_views()
    current.board.place(7, 11, Tile("S"))
    current.rack = (Tile("A"), Tile("T"))
    current.unseen = Counter({"E": 1, "R": 1, "O": 1})
    current.opponent_rack_size = 2
    current.bag_count = 1
    agent = SearchAgent(
        seed=4,
        candidates=2,
        trials=1,
        rollout_depth=2,
        exact_endgame=False,
    )
    agent._current_rack_posterior = RackPosterior(
        particles=((('E', 'R'), 1.0),),
        particle_count=1,
        effective_sample_size=1.0,
        sampling_seconds=0.0,
        updated=True,
    )
    chosen = native_search_choose_depth2(current, agent)
    assert chosen is not None
