from scripts import m389_candidate_support as m389


def test_m389_uses_reduced_registered_holdout_and_distinct_streams():
    assert m389.base.HOLDOUT_WORLDS == 64
    row = {"seed": 20266819, "game_index": 0, "turn_index": 10}
    assert m389._seed("holdout", row) != m389.M388_SEED("holdout", row)


def test_m389_retains_equal_discovery_budgets():
    assert sum(n * r for n, r in zip(m389.base.ACTIVE_NARROW, m389.base.ROUNDS_NARROW)) == 96
    assert sum(n * r for n, r in zip(m389.base.ACTIVE_WIDE, m389.base.ROUNDS_WIDE)) == 96
