from __future__ import annotations

import random
import math
from collections import Counter

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import (
    RackPosterior,
    _initial_rack_particles,
    _multivariate_hypergeom_likelihood,
    systematic_resample,
    update_persistent_rack_posterior,
    update_rack_posterior,
)
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile


def test_counterfactual_choice_support_top_three_or_score_near(monkeypatch):
    from scrabble_engine import opponent_belief

    observed = Move(kind="play", placements=(Placement(7, 8, "A"),), score=24)
    top = Move(kind="play", placements=(Placement(7, 9, "T"),), score=35)
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_topk_static_equity",
        lambda *args, **kwargs: [(5.0, top), (4.0, observed), (3.0, top)],
    )
    assert opponent_belief._counterfactual_choice_supported(
        Board(), [Tile("A")], observed, Lexicon(["A", "T"])
    )

    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_topk_static_equity",
        lambda *args, **kwargs: [(5.0, top)],
    )
    assert opponent_belief._counterfactual_choice_supported(
        Board(), [Tile("A")], observed, Lexicon(["A", "T"])
    )  # score difference is 11

    observed_far = Move(kind="play", placements=observed.placements, score=10)
    assert not opponent_belief._counterfactual_choice_supported(
        Board(), [Tile("A")], observed_far, Lexicon(["A", "T"])
    )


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


def test_systematic_resampling_preserves_weighted_marginal():
    particles = ((('A',), 0.25), (('B',), 0.75))
    sampled = systematic_resample(particles, 1000, rng=random.Random(43))
    assert len(sampled) == 1000
    assert abs(sum(weight for _, weight in sampled) - 1.0) < 1e-12
    assert sum(1 for rack, _ in sampled if rack == ('B',)) == 750


def test_multivariate_hypergeometric_conditions_known_draw_exactly():
    from scrabble_engine.opponent_belief import _multivariate_hypergeom_likelihood

    pool = Counter({'A': 2, 'B': 1, 'C': 1})
    assert _multivariate_hypergeom_likelihood(pool, Counter({'A': 1, 'B': 1})) == 2 / 6
    assert _multivariate_hypergeom_likelihood(pool, Counter({'C': 2})) == 0.0


def test_conditioned_hypergeometric_proposal_matches_exact_normalizer_and_support():
    from scrabble_engine.opponent_belief import _conditional_hypergeom_draw

    pool = Counter({'A': 2, 'B': 2, 'C': 1})
    draws = [
        _conditional_hypergeom_draw(pool, Counter({'A': 1}), 2, random.Random(seed))
        for seed in range(32)
    ]
    assert all(draw is not None and draw['A'] >= 1 for draw, _ in draws)
    assert all(abs(probability - 0.7) < 1e-12 for _, probability in draws)
    guided_draw, guided_probability = _conditional_hypergeom_draw(
        pool,
        Counter({'A': 1}),
        2,
        random.Random(29),
        followup_draw=Counter({'B': 1}),
    )
    assert guided_draw is not None and guided_draw['A'] >= 1
    assert pool['B'] - guided_draw['B'] >= 1
    assert abs(guided_probability - (1 / 3)) < 1e-12
    blank_pool = Counter({'?': 1, 'A': 2, 'B': 1})
    blank_draw, blank_probability = _conditional_hypergeom_draw(
        blank_pool, Counter({'?': 1, 'A': 1}), 2, random.Random(8)
    )
    assert blank_draw == Counter({'?': 1, 'A': 1})
    assert abs(blank_probability - (2 / 6)) < 1e-12


def test_persistent_posterior_initializes_then_conditions_across_observation(monkeypatch):
    import scrabble_engine.opponent_belief as belief

    previous, own_move, current = _transition_views()
    particles = _initial_rack_particles(previous, 256, random.Random(7))
    assert len(particles) == 256
    monkeypatch.setattr(belief, "_move_likelihood", lambda *args, **kwargs: 1.0)
    posterior = update_persistent_rack_posterior(
        previous,
        own_move,
        current,
        None,
        rng=random.Random(19),
        particle_budget=256,
        history_length=3,
    )
    assert posterior.updated
    assert posterior.history_length == 4
    assert posterior.valid_particle_count >= 16
    assert posterior.persistent_states
    assert posterior.proposal_normalizer_mean > 0
    assert abs(sum(weight for _, weight in posterior.particles) - 1.0) < 1e-9
    for rack, weight in posterior.particles:
        assert weight > 0
        assert len(rack) == current.opponent_rack_size
        assert all(count <= current.unseen[token] for token, count in Counter(rack).items())


def test_persistent_posterior_guides_previous_refill_to_new_observed_play(monkeypatch):
    import scrabble_engine.opponent_belief as belief

    previous, own_move, current = _transition_views()
    monkeypatch.setattr(belief, "_move_likelihood", lambda *args, **kwargs: 1.0)
    first = update_persistent_rack_posterior(
        previous,
        own_move,
        current,
        None,
        rng=random.Random(23),
        particle_budget=256,
    )
    assert first.updated and first.persistent_states

    # Second observation: the prior residual rack+bag state can produce R as
    # the next play only through a refill. The proposal must condition that
    # physical refill instead of rejecting every ancestor without R in rack.
    from scrabble_engine.game import PublicView
    from scrabble_engine.tiles import Tile
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import Move
    from scrabble_engine.rules import Placement

    lexicon = Lexicon(["CAT", "CATS", "AS", "RT"])
    previous2 = PublicView(
        board=current.board.copy(), rack=(Tile("S"), Tile("T")),
        unseen=Counter({"E": 1, "R": 1, "O": 1}), opponent_rack_size=2,
        bag_count=1, scores=current.scores, player=0, lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=0,
    )
    own_move2 = Move(kind="play", placements=(Placement(8, 8, "S"),))
    board2 = previous2.board.copy()
    board2.place(8, 8, Tile("S"))
    board2.place(6, 9, Tile("R"))
    current2 = PublicView(
        board=board2, rack=(Tile("T"), Tile("E")),
        unseen=Counter({"O": 1}), opponent_rack_size=1,
        bag_count=0, scores=(40, 25), player=0, lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=0,
    )
    second = update_persistent_rack_posterior(
        previous2, own_move2, current2, first.persistent_states,
        rng=random.Random(29), particle_budget=256, history_length=1,
    )
    assert second.updated, second.fallback_reason
    assert second.history_length == 2
    assert second.valid_particle_count >= 16
    assert second.proposal_normalizer_mean > 0
    assert all(sum(Counter(rack).values()) == current2.opponent_rack_size for rack, _ in second.particles)
    assert all(Counter(rack) <= current2.unseen for rack, _ in second.particles)
    assert abs(sum(weight for _, weight in second.particles) - 1.0) < 1e-9


def test_persistent_style_weights_match_two_action_exact_enumeration(monkeypatch):
    import scrabble_engine.opponent_belief as belief

    previous, own_move, current = _transition_views()

    def fixed_style_likelihood(board, rack, observed_move, **kwargs):
        coefficient = kwargs["leave_coefficient"]
        letter = observed_move.placements[0].letter
        if letter == "S":
            return 0.75 if coefficient == 1.0 else 0.25
        if letter == "R":
            return 0.50 if coefficient == 1.0 else 0.80
        raise AssertionError(f"unexpected observed action {letter}")

    monkeypatch.setattr(belief, "_move_likelihood", fixed_style_likelihood)
    first = update_persistent_rack_posterior(
        previous, own_move, current, None,
        rng=random.Random(41), particle_budget=64,
        style_leave_coefficients=(1.0, 1.25), style_prior=(0.5, 0.5),
    )
    assert first.updated, first.fallback_reason
    assert first.persistent_states
    assert all(
        tuple(round(math.exp(x), 12) for x in state.style_log_posterior) == (0.75, 0.25)
        for state in first.persistent_states
    )

    from scrabble_engine.board import Board
    from scrabble_engine.game import PublicView
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import Move
    from scrabble_engine.rules import Placement
    from scrabble_engine.tiles import Tile

    lexicon = Lexicon(["CAT", "CATS", "AS", "RT"])
    previous2 = PublicView(
        board=current.board.copy(), rack=(Tile("S"), Tile("T")),
        unseen=Counter({"E": 1, "R": 1, "O": 1}), opponent_rack_size=2,
        bag_count=1, scores=current.scores, player=0, lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=0,
    )
    own_move2 = Move(kind="play", placements=(Placement(8, 8, "S"),))
    board2 = previous2.board.copy()
    board2.place(8, 8, Tile("S"))
    board2.place(6, 9, Tile("R"))
    current2 = PublicView(
        board=board2, rack=(Tile("T"), Tile("E")),
        unseen=Counter({"O": 1}), opponent_rack_size=1,
        bag_count=0, scores=(40, 25), player=0, lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=0,
    )
    second = update_persistent_rack_posterior(
        previous2, own_move2, current2, first.persistent_states,
        rng=random.Random(43), particle_budget=64, history_length=1,
        style_leave_coefficients=(1.0, 1.25), style_prior=(0.5, 0.5),
    )
    assert second.updated, second.fallback_reason
    expected = (15.0 / 23.0, 8.0 / 23.0)
    assert all(
        tuple(math.exp(x) for x in state.style_log_posterior) == pytest.approx(expected, abs=1e-12)
        for state in second.persistent_states
    )
    assert abs(sum(weight for _, weight in second.particles) - 1.0) < 1e-12


def test_persistent_state_resampling_preserves_style_posterior():
    from scrabble_engine.opponent_belief import (
        PersistentRackState,
        _resample_persistent_states,
    )

    states = (
        PersistentRackState(("A",), (("B", 2),), 1, 0.25, (math.log(0.75), math.log(0.25))),
        PersistentRackState(("B",), (("A", 2),), 1, 0.75, (math.log(0.25), math.log(0.75))),
    )
    sampled = _resample_persistent_states(states, 16, random.Random(53))
    assert len(sampled) == 16
    assert all(state.style_log_posterior in tuple(s.style_log_posterior for s in states) for state in sampled)


def test_search_agent_accepts_persistent_smc_model():
    from scrabble_engine.agents import SearchAgent

    agent = SearchAgent(
        seed=4,
        candidates=2,
        trials=1,
        rollout_depth=2,
        opponent_rack_model="persistent_observed_play_smc",
        exact_endgame=False,
    )
    assert agent.opponent_rack_model == "persistent_observed_play_smc"
