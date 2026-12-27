from __future__ import annotations

import math
import random
from collections import Counter

from scrabble_engine.opponent_belief import (
    RackPosterior,
    _log_multiset_subset_mass,
    _multivariate_hypergeom_likelihood,
    _conditional_hypergeom_draw,
    _rack_swap_log_acceptance_from_likelihoods,
    update_draw_conditioned_rack_posterior,
    update_resample_move_rack_posterior,
)
from test_observed_play_posterior import _transition_views


def _target_mass(unseen, rack, own_draw, action_likelihood):
    bag = unseen - rack
    return (
        math.exp(_log_multiset_subset_mass(unseen, rack))
        * _multivariate_hypergeom_likelihood(bag, own_draw)
        * action_likelihood
    )


def test_tile_swap_metropolis_ratio_satisfies_detailed_balance():
    unseen = Counter({"A": 3, "B": 2, "C": 2})
    played = Counter({"A": 1})
    own_draw = Counter({"B": 1})
    rack = Counter({"A": 2, "B": 1})
    proposed = Counter({"A": 2, "C": 1})
    action, proposed_action = 0.4, 0.2
    out_token, in_token = "B", "C"

    log_alpha_forward = _rack_swap_log_acceptance_from_likelihoods(
        unseen, rack, proposed, own_draw, action, proposed_action,
        out_token, in_token, played,
    )
    log_alpha_reverse = _rack_swap_log_acceptance_from_likelihoods(
        unseen, proposed, rack, own_draw, proposed_action, action,
        in_token, out_token, played,
    )

    leave, bag = rack - played, unseen - rack
    proposed_leave, proposed_bag = proposed - played, unseen - proposed
    q_forward = leave[out_token] * bag[in_token] / (sum(leave.values()) * sum(bag.values()))
    q_reverse = proposed_leave[in_token] * proposed_bag[out_token] / (
        sum(proposed_leave.values()) * sum(proposed_bag.values())
    )
    forward_flow = _target_mass(unseen, rack, own_draw, action) * q_forward * math.exp(log_alpha_forward)
    reverse_flow = _target_mass(unseen, proposed, own_draw, proposed_action) * q_reverse * math.exp(log_alpha_reverse)
    assert math.isclose(forward_flow, reverse_flow, rel_tol=1e-12)


def test_tiny_bag_resample_move_kernel_preserves_exact_enumerated_posterior():
    unseen = Counter({"A": 2, "B": 2, "C": 1})
    played = Counter({"A": 1})
    own_draw = Counter({"C": 1})
    racks = []
    tokens = sorted(unseen)
    for first in tokens:
        for second in tokens:
            rack = Counter((first, second))
            if any(rack[token] > unseen[token] for token in rack):
                continue
            if rack["A"] == 0:
                continue
            bag = unseen - rack
            own_likelihood = _multivariate_hypergeom_likelihood(bag, own_draw)
            if own_likelihood:
                racks.append(rack)
    likelihood = {
        tuple(sorted(rack.elements())): 0.2 + 0.001 * sum(ord(x) for x in rack)
        for rack in racks
    }
    masses = {
        tuple(sorted(rack.elements())): _target_mass(
            unseen, rack, own_draw, likelihood[tuple(sorted(rack.elements()))]
        )
        for rack in racks
    }
    assert masses

    # Check every legal one-tile swap edge in this finite state space. Equality
    # of pairwise probability flow proves the exact enumerated target is
    # stationary for the resample-move transition.
    for rack in racks:
        rack_key = tuple(sorted(rack.elements()))
        leave = rack - played
        bag = unseen - rack
        for out_token in leave:
            for in_token in bag:
                proposed = rack.copy()
                proposed[out_token] -= 1
                if proposed[out_token] == 0:
                    del proposed[out_token]
                proposed[in_token] += 1
                proposed_key = tuple(sorted(proposed.elements()))
                if proposed_key not in masses:
                    continue
                reverse_action = likelihood[proposed_key]
                forward_log_alpha = _rack_swap_log_acceptance_from_likelihoods(
                    unseen, rack, proposed, own_draw,
                    likelihood[rack_key], reverse_action,
                    out_token, in_token, played,
                )
                reverse_log_alpha = _rack_swap_log_acceptance_from_likelihoods(
                    unseen, proposed, rack, own_draw,
                    reverse_action, likelihood[rack_key],
                    in_token, out_token, played,
                )
                proposed_leave = proposed - played
                proposed_bag = unseen - proposed
                q_forward = leave[out_token] * bag[in_token] / (
                    sum(leave.values()) * sum(bag.values())
                )
                q_reverse = proposed_leave[in_token] * proposed_bag[out_token] / (
                    sum(proposed_leave.values()) * sum(proposed_bag.values())
                )
                forward = masses[rack_key] * q_forward * math.exp(forward_log_alpha)
                reverse = masses[proposed_key] * q_reverse * math.exp(reverse_log_alpha)
                assert math.isclose(forward, reverse, rel_tol=1e-12)


def test_resample_move_posterior_preserves_observed_tiles_and_tile_accounting():
    previous, own_move, current = _transition_views()
    posterior = update_resample_move_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(257),
        particle_budget=32,
        inference_budget_seconds=2.0,
    )

    assert posterior.updated
    assert posterior.particle_count == 32
    assert posterior.resample_move_attempted > 0
    assert posterior.resample_move_unique_after > 0
    assert math.isclose(sum(weight for _, weight in posterior.particles), 1.0)
    for rack, weight in posterior.particles:
        assert weight > 0
        assert len(rack) == current.opponent_rack_size
        assert all(count <= current.unseen[token] for token, count in Counter(rack).items())


def test_resample_move_rejects_own_draw_outside_previous_unseen():
    previous, own_move, current = _transition_views()
    previous.unseen = Counter({"S": 1, "E": 1, "R": 1, "Q": 1, "O": 1, "Z": 1})
    posterior = update_resample_move_rack_posterior(
        previous, own_move, current, rng=random.Random(1), particle_budget=8
    )
    assert not posterior.updated
    assert posterior.fallback_reason == "own_draw_not_in_unseen"


def test_draw_conditioned_proposal_matches_exact_tiny_bag_probabilities():
    unseen = Counter({"A": 2, "B": 2, "C": 1})
    required = Counter({"A": 1})
    own_draw = Counter({"C": 1})
    rng = random.Random(258)
    counts = Counter()
    draws = 10000
    for _ in range(draws):
        rack, _ = _conditional_hypergeom_draw(
            unseen, required, 2, rng, followup_draw=own_draw
        )
        assert rack is not None
        counts[tuple(sorted(rack.elements()))] += 1

    # Exact physical masses are AA: 1 and AB: 4; AC cannot leave a C for A.
    assert set(counts) == {("A", "A"), ("A", "B")}
    assert abs(counts[("A", "A")] / draws - 0.2) < 0.02
    assert abs(counts[("A", "B")] / draws - 0.8) < 0.02


def test_draw_conditioned_posterior_returns_full_legal_current_racks():
    previous, own_move, current = _transition_views()
    posterior = update_draw_conditioned_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(258),
        particle_budget=64,
        inference_budget_seconds=2.0,
    )
    assert posterior.updated
    assert posterior.draw_conditioned_eligible
    assert posterior.draw_conditioned_full_update
    assert posterior.particle_count == 64
    assert posterior.effective_sample_size > 0
    assert abs(sum(weight for _, weight in posterior.particles) - 1.0) < 1e-9
    for rack, weight in posterior.particles:
        assert weight > 0
        assert len(rack) == current.opponent_rack_size
        assert all(count <= current.unseen[token] for token, count in Counter(rack).items())


def test_draw_conditioned_agent_charges_inference_against_rollout_cap(monkeypatch):
    from scrabble_engine import agents
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import Move

    game = Game.new(Lexicon(["AT"]), seed=258)
    view = game.public_view(0)
    monkeypatch.setattr(
        agents,
        "update_draw_conditioned_rack_posterior",
        lambda *args, **kwargs: RackPosterior(
            (), 0, 0.0, 1.25, False, fallback_reason="test"
        ),
    )
    agent = SearchAgent(
        seed=258,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        opponent_rack_model="draw_conditioned_observed_play",
    )
    during = []
    monkeypatch.setattr(
        agent,
        "_choose_impl",
        lambda _view: (during.append(agent.rollout_depth_ms_cap) or Move(kind="pass")),
    )

    agent.choose(view)

    assert during == [4750.0]
    assert agent.rollout_depth_ms_cap == 6000.0
