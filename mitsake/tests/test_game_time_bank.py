import pytest

from scrabble_engine.game_time_bank import GameTimeBank
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import pass_move


def test_game_time_bank_transfers_early_stop_savings_to_a_later_decision():
    bank = GameTimeBank(72_000, 6_000, 12_000)
    assert bank.next_cap_ms() == 6_000
    bank.debit(2_000)  # Early stability stop banks four seconds.
    assert bank.transfer_credit_ms == 4_000
    assert bank.next_cap_ms() == 10_000
    bank.debit(9_500)  # A later hard decision may use the carried credit.
    assert bank.spent_ms == 11_500
    assert bank.remaining_ms == 60_500
    assert bank.transfer_credit_ms == 500


@pytest.mark.parametrize(
    "cap_ms,expected_trials",
    [(0, 4), (750, 8), (6_000, 64), (6_001, 68), (12_000, 128)],
)
def test_game_time_bank_scales_trial_horizon_with_transferred_cap(cap_ms, expected_trials):
    bank = GameTimeBank(72_000, 6_000, 12_000)
    bank.next_cap_ms()
    assert bank.trial_budget_for_cap(cap_ms) == expected_trials
    assert bank.assigned_trial_budgets == [expected_trials]


def test_fixed_game_bank_does_not_transfer_early_stop_savings():
    bank = GameTimeBank(72_000, 6_000, 12_000, transfer_enabled=False)
    assert bank.next_cap_ms() == 6_000
    bank.debit(2_000)
    assert bank.transfer_credit_ms == 0
    assert bank.next_cap_ms() == 6_000


@pytest.mark.parametrize(
    "policy,transfer_enabled",
    [("game_time_fixed", False), ("game_time_bank", True)],
)
def test_search_agent_gets_isolated_game_budget(policy, transfer_enabled):
    kwargs = dict(
        rollout_depth=2,
        rollout_depth_ms_cap=6_000,
        candidates=12,
        trials=64,
        candidate_pool="equity_score_union",
        search_clock_policy=policy,
    )
    first = SearchAgent(**kwargs)
    second = SearchAgent(**kwargs)
    assert first.game_time_bank is not None
    assert first.game_time_bank.initial_ms == 72_000
    assert first.game_time_bank.transfer_enabled is transfer_enabled
    assert second.game_time_bank is not first.game_time_bank
    assert first.search_cooperative_movegen_deadline
    assert first.search_decision_deadline_reserve_ms == 250


@pytest.mark.parametrize("policy", ["game_time_fixed", "game_time_bank"])
def test_game_time_policies_allow_the_registered_cooperative_movegen(policy):
    agent = SearchAgent(
        rollout_depth=2,
        rollout_depth_ms_cap=6_000,
        candidates=12,
        trials=64,
        candidate_pool="equity_score_union",
        depth2_objective="spread",
        search_clock_policy=policy,
        search_cooperative_movegen_deadline=True,
    )
    assert agent.search_cooperative_movegen_deadline


def test_search_agent_debits_elapsed_time_when_search_raises(monkeypatch):
    game = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=785)
    agent = SearchAgent(
        rollout_depth=2,
        rollout_depth_ms_cap=6_000,
        candidates=12,
        trials=64,
        candidate_pool="equity_score_union",
        search_clock_policy="game_time_bank",
    )

    def fail_search(_view):
        raise LookupError("controlled search failure")

    monkeypatch.setattr(agent, "_choose_impl", fail_search)
    with pytest.raises(LookupError, match="controlled search failure"):
        agent.choose(game.public_view())
    assert len(agent.game_time_bank.assigned_caps_ms) == 1
    assert len(agent.game_time_bank.decision_overruns_ms) == 1
    assert agent.game_time_bank.spent_ms > 0.0
    assert agent.game_time_bank.remaining_ms < agent.game_time_bank.initial_ms
    assert agent.rollout_depth_ms_cap == 6_000
    assert agent.total_decision_deadline_ms is None


@pytest.mark.parametrize(
    "policy,expected_trials,minimum_cap_ms",
    [("game_time_fixed", 64, 5_000), ("game_time_bank", 128, 11_000)],
)
def test_search_agent_passes_transferred_cap_and_trials_to_search(
    monkeypatch, policy, expected_trials, minimum_cap_ms
):
    game = Game.new(Lexicon(["AT", "TA", "ATE", "EAT", "TEA"]), seed=785)
    agent = SearchAgent(
        rollout_depth=2,
        rollout_depth_ms_cap=6_000,
        candidates=12,
        trials=64,
        candidate_pool="equity_score_union",
        search_clock_policy=policy,
    )
    agent.game_time_bank.transfer_credit_ms = 6_000
    observed = {}

    def return_pass(_view):
        observed["cap_ms"] = agent.rollout_depth_ms_cap
        observed["trials"] = agent.trials
        return pass_move()

    monkeypatch.setattr(agent, "_choose_impl", return_pass)
    assert agent.choose(game.public_view()).kind == "pass"
    assert observed["cap_ms"] >= minimum_cap_ms
    assert observed["cap_ms"] < 12_000
    assert observed["trials"] == expected_trials
    assert agent.rollout_depth_ms_cap == 6_000
    assert agent.trials == 64


def test_game_time_bank_exhaustion_assigns_zero_and_never_goes_negative():
    bank = GameTimeBank(1_000, 6_000, 12_000)
    assert bank.next_cap_ms() == 1_000
    assert bank.debit(1_500) == 0
    assert bank.spent_ms == 1_500
    assert bank.overrun_ms == 500
    assert bank.next_cap_ms() == 0
    assert bank.debit(100) == 0
    assert bank.spent_ms == 1_600
    assert bank.overrun_ms == 600


def test_game_time_bank_requires_one_debit_for_each_assigned_decision():
    bank = GameTimeBank(1_000, 500, 1_000)
    with pytest.raises(RuntimeError):
        bank.debit(1)
    bank.next_cap_ms()
    with pytest.raises(RuntimeError):
        bank.next_cap_ms()
    bank.debit(100)
    assert bank.next_cap_ms() == 900


@pytest.mark.parametrize(
    "initial,base_decision,max_decision",
    [(-1, 1, 1), (float("nan"), 1, 1), (1, 0, 1), (1, 1, 0), (1, 1, float("inf"))],
)
def test_game_time_bank_rejects_invalid_budgets(initial, base_decision, max_decision):
    with pytest.raises(ValueError):
        GameTimeBank(initial, base_decision, max_decision)


@pytest.mark.parametrize("elapsed", [-1, float("nan"), float("inf")])
def test_game_time_bank_rejects_invalid_debits(elapsed):
    bank = GameTimeBank(100, 50, 100)
    with pytest.raises(ValueError):
        bank.debit(elapsed)
