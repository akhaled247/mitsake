from scripts import m390_protected_incumbent as m390


def test_protected_arm_uses_exact_budget_and_keeps_core_incumbent(monkeypatch):
    draws = []

    def draw(rng, unseen, opponent_size):
        world = [rng.randrange(1_000_000)]
        draws.append(world)
        return world

    def value(view, move, world, seed, deadline):
        # Make candidate 0 the core incumbent and challengers competitive.
        return float((100 - move) + (world[0] % 7) / 100)

    monkeypatch.setattr(m390.base, "_draw_world", draw)
    monkeypatch.setattr(m390, "_value", value)
    result = m390._protected(None, list(range(48)), None, 7, 19, float("inf"))
    assert result["evaluations"] == 96
    assert result["protected_incumbent"] == 0
    assert 0 in result["finalists"]
    assert result["counts_core"] == [4] * 12
    assert result["counts_challengers"] == [3] * 8
    assert len(draws) == 13  # Four core, three scout, six finalist worlds.


def test_m390_streams_are_separate_from_m389():
    from scripts import m389_candidate_support as m389

    row = {"seed": 20266819, "game_index": 0, "turn_index": 10}
    assert m390._seed("holdout", row) != m389._seed("holdout", row)
