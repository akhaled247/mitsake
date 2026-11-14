import random

from scripts import m388_candidate_support as m388


def test_frozen_schedules_use_exact_equal_call_budgets():
    assert sum(n * r for n, r in zip(m388.ACTIVE_NARROW, m388.ROUNDS_NARROW)) == 96
    assert sum(n * r for n, r in zip(m388.ACTIVE_WIDE, m388.ROUNDS_WIDE)) == 96


def test_paired_sequential_shares_world_within_stage(monkeypatch):
    calls = []

    def draw(rng, unseen, opponent_size):
        world = [rng.randrange(1_000_000)]
        calls.append(world)
        return world

    def value(view, move, world, seed, deadline):
        return float((move * 17 + world[0]) % 101)

    monkeypatch.setattr(m388, "_draw_world", draw)
    monkeypatch.setattr(m388, "_value", value)
    result = m388._sequential(
        list(range(12)), None, None, 1, 4,
        m388.ACTIVE_NARROW, m388.ROUNDS_NARROW, float("inf"),
    )
    assert result["evaluations"] == 96
    assert sum(result["counts"]) == 96
    assert len(calls) == sum(m388.ROUNDS_NARROW)
