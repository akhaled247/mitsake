from fractions import Fraction as F

from scripts.m860_oos import exact_oracle, exact_payoff, exploitability, local_subgame_policy
from scrabble_engine.m860_oos import (
    INSIDE, OOS, _counterfactual_terms, mixture_probabilities, terminal_rows,
)


def _exact_regrets(player, sigma0, sigma1):
    if player == 0:
        v_left = F(2, 3) + F(1, 3) * 3 * sigma1[0]
        v_right = F(1, 3) * 3 * sigma1[1]
        base = sigma0[0] * v_left + sigma0[1] * v_right
        return (v_left - base, v_right - base)
    v_left = F(1, 3) * (sigma0[0] * -3 + sigma0[1] * 0)
    v_right = F(1, 3) * (sigma0[0] * 0 + sigma0[1] * -3)
    base = sigma1[0] * v_left + sigma1[1] * v_right
    return (v_left - base, v_right - base)


def test_independent_exact_nonlocality_oracle_and_local_exploitability():
    p0, p1, value = exact_oracle()
    local0, local1 = local_subgame_policy()
    assert (p0, p1, value) == (F(1, 2), F(1, 6), F(5, 6))
    assert exploitability(float(p0), float(p1)) < 1e-12
    assert abs(exploitability(float(local0), float(local1)) - 1 / 3) < 1e-12
    assert exact_payoff(F(1, 2), F(1, 2)) == F(5, 6)


def test_target_mixture_has_positive_normalized_mass_on_every_terminal():
    for updater in (0, 1):
        rows = terminal_rows((0.3, 0.7), (0.6, 0.4), updater, frozenset({0, 1}))
        for delta in (0.0, 0.5):
            q = mixture_probabilities(rows, delta)
            assert len(q) == 6
            assert all(probability > 0 for _, probability in q)
            assert abs(sum(probability for _, probability in q) - 1.0) < 1e-12
            for terminal, full, target in rows:
                expected = (1.0 - delta) * full + delta * target
                actual = next(probability for sampled, probability in q if sampled == terminal)
                assert abs(actual - expected) < 1e-12
                assert terminal.utility0 + (-terminal.utility0) == 0.0
            target_mass = sum(prob for terminal, _, prob in rows if terminal.chance == INSIDE)
            assert abs(target_mass - 1.0) < 1e-12


def test_sampled_counterfactual_regret_estimator_is_unbiased_by_exact_enumeration():
    sigma0 = (0.3, 0.7)
    sigma1 = (0.6, 0.4)
    for updating_player in (0, 1):
        rows = terminal_rows(sigma0, sigma1, updating_player, frozenset({0, 1}))
        q_rows = mixture_probabilities(rows, 0.5)
        observed = [0.0, 0.0]
        for terminal, q in q_rows:
            sampled_action = terminal.p0_action if updating_player == 0 else terminal.p1_action
            if sampled_action is None:
                continue
            reach, continuation = _counterfactual_terms(
                terminal, updating_player, {0: sigma0, 1: sigma1}
            )
            utility = terminal.utility0 if updating_player == 0 else -terminal.utility0
            estimate = reach * continuation * utility / q
            current = (sigma0 if updating_player == 0 else sigma1)[sampled_action]
            for candidate in (0, 1):
                observed[candidate] += q * ((1.0 if candidate == sampled_action else 0.0) - current) * estimate
        expected = tuple(float(v) for v in _exact_regrets(updating_player, sigma0, sigma1))
        assert abs(observed[0] - expected[0]) < 1e-10
        assert abs(observed[1] - expected[1]) < 1e-10


def test_targeted_and_untargeted_runs_reach_all_information_sets():
    for delta in (0.0, 0.5):
        solver = OOS(delta=delta, rng_seed=8600001)
        solver.run(3000)
        assert solver.known == {0, 1}
        policy = solver.average_policy()
        assert all(0.0 <= probability <= 1.0 for row in policy.values() for probability in row)
        assert all(abs(sum(row) - 1.0) < 1e-12 for row in policy.values())
