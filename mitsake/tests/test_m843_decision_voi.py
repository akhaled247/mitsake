from fractions import Fraction as F

from scripts.m843_decision_voi import (
    IRRELEVANT_PERFECT,
    NULL_SIGNAL,
    PRIOR,
    RELEVANT_NOISY,
    RELEVANT_PERFECT,
    UTILITIES,
    independent_oracle,
)
from scrabble_engine.m843_decision_voi import evaluate_signal


def test_exact_voi_matches_independent_joint_mass_oracle():
    for signal in (NULL_SIGNAL, RELEVANT_PERFECT, IRRELEVANT_PERFECT, RELEVANT_NOISY):
        treatment = evaluate_signal(PRIOR, UTILITIES, signal)
        base, informed, voi, masses = independent_oracle(PRIOR, UTILITIES, signal)
        assert treatment.expected_value_without_signal == base
        assert treatment.expected_value_with_signal == informed
        assert treatment.voi == voi
        assert sum(masses.values(), F(0)) == 1


def test_information_entropy_can_rank_a_decision_irrelevant_signal_first():
    irrelevant = evaluate_signal(PRIOR, UTILITIES, IRRELEVANT_PERFECT)
    noisy = evaluate_signal(PRIOR, UTILITIES, RELEVANT_NOISY)
    assert irrelevant.information_bits > noisy.information_bits
    assert irrelevant.voi == 0
    assert noisy.voi > 0


def test_perfect_signal_value_and_free_information_monotonicity():
    result = evaluate_signal(PRIOR, UTILITIES, RELEVANT_PERFECT)
    assert result.expected_value_without_signal == F(5)
    assert result.expected_value_with_signal == F(10)
    assert result.voi == F(5)
    assert evaluate_signal(PRIOR, UTILITIES, NULL_SIGNAL).voi == 0
