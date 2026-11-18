from types import SimpleNamespace

from scrabble_engine.agents import SearchAgent
from scrabble_engine.moves import Move
from scrabble_engine.opponent_belief import (
    observed_action_bag_before,
    phase_conditioned_action_temperature,
)
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile


def _transition(previous_bag: int, current_bag: int):
    previous = SimpleNamespace(
        rack=tuple(Tile(letter) for letter in "ABCDEFG"),
        bag_count=previous_bag,
    )
    move = Move(kind="play", placements=(Placement(7, 7, "A"),))
    current = SimpleNamespace(
        rack=tuple(Tile(letter) for letter in "BCDEFGH"),
        bag_count=current_bag,
    )
    return previous, move, current


def test_phase_temperature_uses_bag_before_observed_action_after_our_refill():
    transition = _transition(previous_bag=11, current_bag=10)
    assert observed_action_bag_before(*transition) == 10
    assert phase_conditioned_action_temperature(*transition) == 6.0


def test_phase_temperature_falls_back_below_observed_action_boundary():
    transition = _transition(previous_bag=10, current_bag=9)
    assert observed_action_bag_before(*transition) == 9
    assert phase_conditioned_action_temperature(*transition) == 3.0


def test_phase_temperature_requires_current_bag_boundary_too():
    transition = _transition(previous_bag=12, current_bag=9)
    assert observed_action_bag_before(*transition) == 11
    assert phase_conditioned_action_temperature(*transition) == 3.0


def test_phase_temperature_falls_back_when_own_action_is_not_a_play():
    previous, _, current = _transition(previous_bag=20, current_bag=19)
    assert phase_conditioned_action_temperature(previous, Move(kind="pass"), current) == 3.0


def test_phase_budgeted_posterior_is_an_opt_in_depth_two_model():
    agent = SearchAgent(
        seed=639,
        rollout_depth=2,
        opponent_rack_model="observed_play_softmax_phase_budgeted_posterior",
    )
    assert agent.opponent_rack_model == "observed_play_softmax_phase_budgeted_posterior"
