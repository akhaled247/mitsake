import math

import pytest

from scrabble_engine.game_search_budget import GameSearchBudget


def test_exact_conservation_and_positive_carry():
    ledger = GameSearchBudget(100.0, 250.0)
    assert ledger.begin_decision().cap_ms == 100.0
    assert ledger.finish_decision(40.0) == 60.0
    assert ledger.begin_decision().cap_ms == 160.0
    assert ledger.finish_decision(160.0) == 0.0
    ledger.assert_conserved()
    assert ledger.charged_ms == 200.0
    assert ledger.balance_ms == 0.0


def test_hard_cap_retains_unspent_credit_for_future_turns():
    ledger = GameSearchBudget(100.0, 150.0)
    assert ledger.begin_decision().cap_ms == 100.0
    ledger.finish_decision(0.0)
    assert ledger.begin_decision().cap_ms == 150.0
    ledger.finish_decision(120.0)
    assert ledger.balance_ms == 80.0
    assert ledger.begin_decision().cap_ms == 150.0
    ledger.finish_decision(150.0)
    ledger.assert_conserved()


def test_overrun_becomes_debt_and_can_zero_a_later_cap():
    ledger = GameSearchBudget(100.0, 300.0)
    assert ledger.begin_decision().cap_ms == 100.0
    ledger.finish_decision(250.0)
    assert ledger.balance_ms == -150.0
    assert ledger.begin_decision().cap_ms == 0.0
    ledger.finish_decision(0.0)
    assert ledger.balance_ms == -50.0
    assert ledger.begin_decision().cap_ms == 50.0
    ledger.finish_decision(50.0)
    ledger.assert_conserved()


def test_single_open_ticket_and_required_order():
    ledger = GameSearchBudget(10.0, 20.0)
    with pytest.raises(RuntimeError):
        ledger.finish_decision(1.0)
    ledger.begin_decision()
    with pytest.raises(RuntimeError):
        ledger.begin_decision()
    with pytest.raises(RuntimeError):
        ledger.assert_conserved()
    ledger.finish_decision(5.0)
    ledger.assert_conserved()


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, -math.inf, math.nan])
def test_invalid_configuration_rejected(value):
    with pytest.raises(ValueError):
        GameSearchBudget(value, 10.0)
    with pytest.raises(ValueError):
        GameSearchBudget(10.0, value)


@pytest.mark.parametrize("elapsed", [-1.0, math.inf, -math.inf, math.nan])
def test_invalid_charge_does_not_close_ticket(elapsed):
    ledger = GameSearchBudget(10.0, 20.0)
    ledger.begin_decision()
    with pytest.raises(ValueError):
        ledger.finish_decision(elapsed)
    assert ledger.decisions == 0
    ledger.finish_decision(0.0)


def test_independent_game_ledgers_do_not_share_credit_or_debt():
    first_player_first_game = GameSearchBudget(100.0, 300.0)
    first_player_second_game = GameSearchBudget(100.0, 300.0)
    second_player_first_game = GameSearchBudget(100.0, 300.0)
    first_player_first_game.begin_decision()
    first_player_first_game.finish_decision(250.0)
    assert first_player_first_game.balance_ms == -150.0
    assert first_player_second_game.begin_decision().cap_ms == 100.0
    assert second_player_first_game.begin_decision().cap_ms == 100.0
