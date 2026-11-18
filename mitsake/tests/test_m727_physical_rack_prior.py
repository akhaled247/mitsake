from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

from scrabble_engine.opponent_belief import _physical_rack_prior_importance


def test_residual_proposal_importance_recovers_complete_rack_multiplicity():
    pool = Counter({"A": 2, "B": 1})
    played = Counter({"A": 1})
    residual_a = Counter({"A": 1})
    residual_b = Counter({"B": 1})

    ratio_a = _physical_rack_prior_importance(pool, played, residual_a)
    ratio_b = _physical_rack_prior_importance(pool, played, residual_b)

    # q(residual) is proportional to C(pool[t], residual[t]); multiplying
    # by the ratio must recover C(pool[t] + played[t], residual[t] + played[t]).
    proposal_a = comb(2, 1)
    proposal_b = comb(1, 1)
    target_a = comb(3, 2)
    target_b = comb(3, 1) * comb(1, 1)
    assert proposal_a * ratio_a == target_a
    assert proposal_b * ratio_b == target_b


def test_physical_prior_correction_accounts_for_played_duplicates_and_blanks():
    pool = Counter({"?": 1, "A": 2, "B": 1})
    played = Counter({"A": 1, "?": 1})
    residual = Counter({"A": 1, "B": 1})

    ratio = _physical_rack_prior_importance(pool, played, residual)
    proposal_multiplicity = comb(2, 1) * comb(1, 1)
    full_rack_multiplicity = comb(3, 2) * comb(2, 1) * comb(1, 1)
    assert proposal_multiplicity * ratio == full_rack_multiplicity


def test_impossible_residual_multiset_has_zero_importance():
    assert _physical_rack_prior_importance(
        Counter({"A": 1}), Counter({"B": 1}), Counter({"A": 2})
    ) == 0.0


def test_corrected_proposal_measure_matches_exhaustive_physical_current_racks():
    pool = Counter({"A": 2, "B": 1, "?": 1})
    played = Counter({"A": 1})
    residual_size = 1
    refill_count = 1
    likelihood = {
        ("A", "A"): Fraction(1, 4),
        ("A", "B"): Fraction(1, 2),
        ("A", "?"): Fraction(3, 4),
        ("B", "B"): Fraction(1, 3),
        ("B", "?"): Fraction(1, 5),
    }
    physical = [tile for tile, n in sorted(pool.items()) for _ in range(n)]
    original = pool + played
    exact = Counter()
    corrected_proposal = Counter()
    residual_denominator = comb(len(physical), residual_size)

    for indices in combinations(range(len(physical)), residual_size):
        residual = Counter(physical[i] for i in indices)
        residual_key = tuple(sorted(residual.elements()))
        old_rack = tuple(sorted((*residual_key, *played.elements())))
        action_weight = likelihood.get(old_rack, Fraction())
        if not action_weight:
            continue
        prior_mass = Fraction(
            comb(original["A"], residual["A"] + played["A"])
            * comb(original["B"], residual["B"] + played["B"])
            * comb(original["?"], residual["?"] + played["?"]),
            1,
        )
        proposal_mass = Fraction(
            comb(pool["A"], residual["A"])
            * comb(pool["B"], residual["B"])
            * comb(pool["?"], residual["?"]),
            residual_denominator,
        )
        correction = _physical_rack_prior_importance(pool, played, residual)
        assert proposal_mass * Fraction(str(correction)) == (
            prior_mass / residual_denominator
        )

        remainder = pool - residual
        remaining = [tile for tile, n in sorted(remainder.items()) for _ in range(n)]
        refill_denominator = comb(len(remaining), refill_count)
        for draw_indices in combinations(range(len(remaining)), refill_count):
            refill = Counter(remaining[i] for i in draw_indices)
            current = tuple(sorted((*residual_key, *refill.elements())))
            refill_probability = Fraction(1, refill_denominator)
            exact[current] += prior_mass * action_weight * refill_probability
            corrected_proposal[current] += (
                proposal_mass * Fraction(str(correction))
                * action_weight * refill_probability
            )

    exact_total = sum(exact.values())
    proposal_total = sum(corrected_proposal.values())
    assert {rack: mass / exact_total for rack, mass in exact.items()} == {
        rack: mass / proposal_total for rack, mass in corrected_proposal.items()
    }


def test_update_returns_matched_physical_prior_and_action_posterior(monkeypatch):
    import random

    from scrabble_engine import opponent_belief
    from scrabble_engine.opponent_belief import update_rack_posterior
    from test_observed_play_posterior import _transition_views

    previous, own_move, current = _transition_views()
    monkeypatch.setattr(
        opponent_belief,
        "_move_likelihood_batch",
        lambda board, racks, observed, **kwargs: [
            0.8 if any(tile.letter == "E" for tile in rack) else 0.2
            for rack in racks
        ],
    )
    posterior = update_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(7270301),
        particle_budget=64,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        diagnostic_expose_partial=True,
        physical_prior_correction=True,
    )

    assert posterior.updated
    assert len(posterior.diagnostic_partial_particles) > 0
    assert len(posterior.diagnostic_physical_prior_particles) > 0
    assert abs(sum(w for _, w in posterior.diagnostic_partial_particles) - 1.0) < 1e-12
    assert abs(sum(w for _, w in posterior.diagnostic_physical_prior_particles) - 1.0) < 1e-12
    assert sum(count for _, count in posterior.diagnostic_proposal_counts) == 64
    assert posterior.diagnostic_partial_particles != posterior.diagnostic_physical_prior_particles
