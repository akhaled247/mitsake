from collections import Counter

from scripts.m840_persistent_exchange_type import POOLS, sample_episode
from scrabble_engine.m840_latent_exchange_policy import (
    TYPES,
    action_probability,
    exchange_actions,
    exchange_sequence_posterior,
)
from scrabble_engine.m840_physical_oracle import physical_instance_posterior


def _rack_marginal(posterior):
    return dict(posterior.rack_probabilities)


def test_m840_policy_action_probabilities_normalize_for_every_type():
    rack = ("A", "A", "B")
    actions = exchange_actions(rack)
    assert len(actions) == len(set(actions))
    for policy_type in TYPES:
        assert sum((action_probability(rack, a, policy_type) for a in actions), start=0) == 1


def test_m840_persistent_and_reset_posteriors_match_physical_oracle():
    pool = POOLS[0]
    evidence = (("A",), ("B",))
    for persistent in (True, False):
        posterior = exchange_sequence_posterior(
            pool, 3, evidence, persistent_type=persistent
        )
        oracle, evidence_mass = physical_instance_posterior(
            pool, 3, evidence, persistent_type=persistent
        )
        actual = (
            {(kind, rack): p for kind, rack, p in posterior.type_rack_probabilities}
            if persistent
            else _rack_marginal(posterior)
        )
        assert actual == oracle
        assert posterior.evidence_probability == evidence_mass


def test_m840_one_observation_persistent_and_reset_rack_posteriors_are_equal():
    pool = POOLS[1]
    evidence = (("A",),)
    persistent = exchange_sequence_posterior(pool, 3, evidence, persistent_type=True)
    reset = exchange_sequence_posterior(pool, 3, evidence, persistent_type=False)
    assert _rack_marginal(persistent) == _rack_marginal(reset)


def test_m840_redraw_excludes_exchanged_tiles_until_after_draw():
    pool = Counter({"A": 1, "B": 9})
    posterior = exchange_sequence_posterior(pool, 3, (("A",),))
    assert _rack_marginal(posterior) == {("B", "B", "B"): 1}
    oracle, _ = physical_instance_posterior(
        pool, 3, (("A",),), persistent_type=True
    )
    oracle_rack = Counter()
    for (_, rack), probability in oracle.items():
        oracle_rack[rack] += probability
    assert _rack_marginal(posterior) == dict(oracle_rack)


def test_m840_episode_generation_is_seed_reproducible_and_conserves_pool():
    first = sample_episode(POOLS[0], "DIVERSITY", 8400001)
    second = sample_episode(POOLS[0], "DIVERSITY", 8400001)
    assert first == second
    observed = Counter(first["true_current_rack"])
    assert sum(observed.values()) == 3
    assert len(first["observed_exchanges"]) == 2
