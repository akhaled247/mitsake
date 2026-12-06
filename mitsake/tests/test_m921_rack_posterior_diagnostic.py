from collections import Counter
from types import SimpleNamespace

import pytest

from scripts.m921_rack_posterior_predictive_diagnostic import (
    _brier,
    _posterior_presence,
    _posterior_seed,
    _rack_counter,
    _uniform_presence,
)


def test_uniform_presence_uses_multivariate_hypergeometric_prior():
    view = SimpleNamespace(unseen=Counter({"A": 1, "B": 1, "C": 1}), opponent_rack_size=2)
    assert _uniform_presence(view, "A") == pytest.approx(2 / 3)
    assert _uniform_presence(view, "Z") == 0.0
    assert _uniform_presence(SimpleNamespace(unseen=Counter({"A": 1}), opponent_rack_size=0), "A") == 0.0


def test_posterior_presence_aggregates_weighted_particle_mass():
    posterior = SimpleNamespace(particles=((('A', 'B'), 0.25), (('B', 'C'), 0.75)))
    assert _posterior_presence(posterior, "A") == 0.25
    assert _posterior_presence(posterior, "B") == 1.0
    assert _posterior_presence(posterior, "Z") == 0.0


def test_binary_presence_brier_scores_all_27_physical_types():
    true_rack = Counter({"?": 1, "A": 2})
    exact = [1.0 if token in ("?", "A") else 0.0 for token in ["?", *"ABCDEFGHIJKLMNOPQRSTUVWXYZ"]]
    assert _brier(exact, true_rack) == 0.0
    assert _brier([0.0] * 27, Counter()) == 0.0


def test_actual_rack_tokens_canonicalize_to_physical_tiles():
    assert _rack_counter("A?BC") == Counter({"A": 1, "?": 1, "B": 1, "C": 1})


def test_m921_seed_domains_are_deterministic_and_distinct():
    master = "1" * 64
    assert _posterior_seed(master, 20297751, 9) == _posterior_seed(master, 20297751, 9)
    assert _posterior_seed(master, 20297751, 9) != _posterior_seed(master, 20297752, 9)
    assert _posterior_seed(master, 20297751, 9) != _posterior_seed(
        master, 20297751, 9, value=True, scenario_index=0
    )
