from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_information_mcts import (
    determinization_key,
    public_observation_key,
)
from scrabble_engine.m683_rollout import physical_assignment, top_equity_support
from scrabble_engine.m694_decision_value import (
    evaluate_both_arms,
    heldout_world_seed,
    train_root,
)
from scrabble_engine.endgame import _clone_for_search
from scrabble_engine.tiles import Tile


def test_m694_public_keys_merge_only_observation_equivalent_worlds():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=9921)
    view = game.public_view(0)
    rack_a, bag_a = physical_assignment(view.unseen, view.opponent_rack_size, 10)
    rack_b, bag_b = physical_assignment(view.unseen, view.opponent_rack_size, 11)
    first, second = _clone_for_search(game), _clone_for_search(game)
    tile = lambda token: Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
    first.racks[1] = [tile(token) for token in rack_a]
    first.bag = [tile(token) for token in reversed(bag_a)]
    second.racks[1] = [tile(token) for token in rack_b]
    second.bag = [tile(token) for token in reversed(bag_b)]
    assert public_observation_key(first, 0) == public_observation_key(second, 0)
    assert determinization_key(first, 0) != determinization_key(second, 0)


def test_m694_heldout_world_stream_is_stable_and_separate_from_training():
    assert heldout_world_seed("M694-test", 0, 0) == heldout_world_seed("M694-test", 0, 0)
    assert heldout_world_seed("M694-test", 0, 0) != heldout_world_seed("M694-test", 0, 1)
    assert heldout_world_seed("M694-heldout", 0, 0) != heldout_world_seed("M694-train", 0, 0)


def test_m694_training_and_evaluation_spend_fixed_paired_budgets():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=9922)
    actions = top_equity_support(game, count=4)
    assert len(actions) == 4
    arms = train_root(game, actions, root_player=game.turn, root_id="M694-tier1",
                      repetitions=1, simulations=8)
    assert set(arms) == {"treatment", "control"}
    for rows in arms.values():
        assert len(rows) == 1
        assert rows[0]["simulation_count"] == 8
        assert sum(rows[0]["root_action_counts"]) == 8
        assert rows[0]["selected_root_index"] in range(4)
    treatment, control = evaluate_both_arms(
        game, actions, arms["treatment"][0]["selected_root_index"],
        arms["control"][0]["selected_root_index"], root_player=game.turn,
        root_id="M694-tier1-eval", repetitions=1, worlds_per_repetition=2,
    )
    assert treatment[0]["world_seeds"] == control[0]["world_seeds"]
    assert treatment[0]["world_count"] == control[0]["world_count"] == 2


def test_m694_training_rejects_nonregistered_support_and_budget():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=9923)
    actions = top_equity_support(game, count=4)
    try:
        train_root(game, actions[:3], root_player=game.turn, root_id="bad", simulations=8)
    except ValueError as exc:
        assert "support" in str(exc)
    else:
        raise AssertionError("M694 accepted a non-four-action root support")
