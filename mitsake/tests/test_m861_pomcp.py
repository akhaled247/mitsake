from fractions import Fraction as F

from scripts.m861_pomcp import exact_channel, exact_values
from scrabble_engine.m861_pomcp import HistoryTreePlanner, SAFE, SAMPLE, channel


def test_independent_exact_bayesian_oracle_for_all_observation_channels():
    noisy = exact_values("noisy")
    perfect = exact_values("perfect")
    null = exact_values("null")
    assert (noisy["safe_value"], noisy["sample_value"], noisy["optimal_action"]) == (
        F(18, 25), F(7, 10), SAFE
    )
    assert (perfect["safe_value"], perfect["sample_value"], perfect["optimal_action"]) == (
        F(18, 25), F(9, 10), SAMPLE
    )
    assert (null["safe_value"], null["sample_value"], null["optimal_action"]) == (
        F(18, 25), F(7, 30), SAFE
    )


def test_treatment_history_keys_do_not_include_sampled_hidden_state():
    planner = HistoryTreePlanner(8619001)
    planner.run(channel("noisy"), 1000)
    assert planner.hidden_state_keys == set()
    assert all(isinstance(key, str) for key in planner.history_keys())
    assert set(planner.history_keys()) <= {"A", "B", "C"}


def test_leaked_determinization_control_has_hidden_specific_nodes():
    planner = HistoryTreePlanner(8619002, leaks_hidden_state=True)
    planner.run(channel("noisy"), 2000)
    assert planner.hidden_state_keys == {0, 1, 2}
    assert all(isinstance(key, tuple) and len(key) == 2 for key in planner.history_keys())


def test_channel_rows_are_positive_normalized_and_replayable():
    for scenario in ("noisy", "perfect", "null"):
        rows = channel(scenario)
        exact_rows = exact_channel(scenario)
        assert set(rows) == {0, 1, 2}
        assert {state: set(row) for state, row in rows.items()} == {
            state: set(row) for state, row in exact_rows.items()
        }
        assert all(abs(rows[state][obs] - float(exact_rows[state][obs])) <= 1e-15
                   for state in range(3) for obs in exact_rows[state])
        assert all(probability > 0 for row in rows.values() for probability in row.values())
        assert all(abs(sum(row.values()) - 1.0) < 1e-12 for row in rows.values())
