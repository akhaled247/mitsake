from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from scrabble_engine.agents import RandomAgent
from scrabble_engine.m675_exact_search import root_observation_key
from scrabble_engine.m683_information_mcts import (
    PublicInformationMCTS,
    determinization_key,
    public_observation_key,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.m675_exact_search import SearchBudget
from scrabble_engine.m683_exact import (
    multiset_root_value,
    physical_index_clairvoyant_root_value,
    physical_index_root_value,
)
from scrabble_engine.m683_rollout import (
    PublicObservationRollout,
    physical_assignment,
    run_repetition,
    scenario_seed,
    top_equity_support,
)
from scrabble_engine.tiles import Tile
from tests.abstract_inventory import repeated_a_game


def _worlds():
    lex = Lexicon(["ACT", "CAT", "TAC", "AT", "TA"])
    first = Game(lex, seed=683)
    first.racks[0] = [Tile("C"), Tile("A"), Tile("T")]
    first.racks[1] = [Tile("B"), Tile("D")]
    first.bag = [Tile("E"), Tile("F")]
    first.turn = 0
    first.scores = [24, 17]
    first.history = [
        {"player": 1, "notation": "AB?", "score": 12, "scores": (12, 17)}
    ]

    second = Game(lex, seed=999)
    second.racks[0] = [Tile("T"), Tile("A"), Tile("C")]
    second.racks[1] = [Tile("E"), Tile("D")]
    second.bag = [Tile("F"), Tile("B")]
    second.turn = 0
    second.scores = [24, 17]
    second.history = [dict(first.history[0])]
    return first, second


def test_m683_public_key_matches_independent_reference_and_hides_tiles():
    first, second = _worlds()
    key = public_observation_key(first, 0)
    assert key == public_observation_key(second, 0)
    assert key == root_observation_key(first, 0)
    assert key == root_observation_key(second, 0)
    assert determinization_key(first, 0) != determinization_key(second, 0)

    second.scores[0] += 1
    assert public_observation_key(first, 0) != public_observation_key(second, 0)


def test_m683_public_key_changes_for_each_visible_state_component():
    game, _ = _worlds()
    original = public_observation_key(game, 0)

    game.board.grid[7][7] = Tile("Z")
    assert public_observation_key(game, 0) != original
    game.board.grid[7][7] = None

    game.scores[0] += 1
    assert public_observation_key(game, 0) != original
    game.scores[0] -= 1

    game.turn = 1
    assert public_observation_key(game, 0) != original
    game.turn = 0

    game.racks[0].append(Tile("G"))
    assert public_observation_key(game, 0) != original
    game.racks[0].pop()

    game.bag.pop()
    assert public_observation_key(game, 0) != original
    game.bag.append(Tile("F"))

    game.consecutive_zeros += 1
    assert public_observation_key(game, 0) != original
    game.consecutive_zeros -= 1

    game.history.append({"player": 0, "notation": "A1", "score": 3, "scores": (27, 17)})
    assert public_observation_key(game, 0) != original
    game.history.pop()

    game.over = True
    assert public_observation_key(game, 0) != original
    game.over = False
    game.end_reason = "fixture"
    assert public_observation_key(game, 0) != original


def test_m683_public_tree_merges_hidden_worlds_but_control_does_not():
    first, second = _worlds()
    actions = tuple(generate_plays(first.board, first.racks[0], first.lexicon)[:4])
    assert len(actions) == 4

    shared = PublicInformationMCTS(root_player=0)
    first_key, first_action = shared.select(first, actions)
    shared.backpropagate(((first_key, first_action),), reward=3.0)
    second_key, second_action = shared.select(second, actions)
    assert second_key == first_key
    assert second_action != first_action
    assert len(shared.nodes) == 1
    assert sum(shared.root_counts(first)) == 1

    control = PublicInformationMCTS(root_player=0, omniscient_control=True)
    control_key_a, action_a = control.select(first, actions)
    control.backpropagate(((control_key_a, action_a),), reward=3.0)
    control_key_b, _ = control.select(second, actions)
    assert control_key_a != control_key_b
    assert len(control.nodes) == 2


def test_m683_fixed_updates_preserve_legal_support_and_recommend_best_mean():
    game, _ = _worlds()
    actions = tuple(generate_plays(game.board, game.racks[0], game.lexicon)[:4])
    tree = PublicInformationMCTS(root_player=0)
    rewards = (1.0, 4.0, 2.0, 3.0, 6.0, 5.0, 7.0, 8.0)
    for reward in rewards:
        key, action = tree.select(game, actions)
        assert action in actions
        tree.backpropagate(((key, action),), reward)
    assert sum(tree.root_counts(game)) == len(rewards)
    assert tree.recommend(game) in actions
    assert tree.recommend(game) == actions[1]


def test_m683_information_node_rejects_action_support_drift():
    game, _ = _worlds()
    actions = tuple(generate_plays(game.board, game.racks[0], game.lexicon)[:4])
    tree = PublicInformationMCTS(root_player=0)
    key, action = tree.select(game, actions)
    tree.backpropagate(((key, action),), 0.0)
    try:
        tree.select(game, actions[:-1])
    except ValueError as exc:
        assert "support changed" in str(exc)
    else:
        raise AssertionError("information node accepted a changed action support")


def test_m683_rollouts_use_physical_worlds_and_spend_fixed_budget():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=6830001)
    agents = [RandomAgent(seed=6830021), RandomAgent(seed=6830022)]
    plies = 0
    while not game.over and len(game.bag) > 3 and plies < 150:
        game.apply(agents[game.turn].choose(game.public_view(game.turn)))
        plies += 1
    assert not game.over
    assert 1 <= len(game.bag) <= 3

    root_player = game.turn
    actions = top_equity_support(game, 4)
    assert len(actions) == 4
    for omniscient in (False, True):
        tree = PublicInformationMCTS(
            root_player=root_player, omniscient_control=omniscient
        )
        rollout = PublicObservationRollout(
            game, root_player=root_player, root_actions=actions, tree=tree
        )
        rewards = run_repetition(
            rollout, root_id="fixture-6830001", repetition=0, simulations=4
        )
        assert len(rewards) == 4
        assert sum(tree.root_counts(game)) == 4
        assert tree.recommend(game) in actions
        assert all(isinstance(reward, int) for reward in rewards)


def test_m683_common_scenario_assignment_is_deterministic_and_conserves_tiles():
    unseen = {"A": 3, "B": 2, "?": 1}
    first = physical_assignment(unseen, 4, seed=683123456)
    second = physical_assignment(unseen, 4, seed=683123456)
    assert first == second
    rack, bag = first
    assert len(rack) == 4
    assert len(bag) == 2
    assert {token: (*rack, *bag).count(token) for token in unseen} == unseen


def test_m683_exact_physical_and_multiset_oracles_match_and_respect_information():
    lex = Lexicon(["A" * n for n in range(2, 16)])
    game = repeated_a_game(lex, seed=683, other="BC")
    game.board.grid = [[None for _ in range(15)] for _ in range(15)]
    for row in range(6):
        game.board.grid[row] = [Tile("A") for _ in range(15)]
    game.board.grid[6][:5] = [Tile("A") for _ in range(5)]
    game.board.grid[6][4] = None
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.board.sync_placed_count()
    game.turn = 0
    game.scores = [20, 18]
    game.racks = [[Tile("A"), Tile("A")], [Tile("A"), Tile("A")]]
    game.bag = [Tile("B"), Tile("C")]
    game.assert_tile_invariant()

    first_action = generate_plays(game.board, game.racks[0], game.lexicon)[0]
    physical = physical_index_root_value(
        game, root_player=0, first_action=first_action, budget=SearchBudget()
    )
    multiset = multiset_root_value(
        game, root_player=0, first_action=first_action, budget=SearchBudget()
    )
    clairvoyant = physical_index_clairvoyant_root_value(
        game, root_player=0, first_action=first_action, budget=SearchBudget()
    )
    assert physical == multiset
    assert physical <= clairvoyant


def test_m683_registered_budget_and_common_scenario_indices():
    class CountTree:
        def __init__(self):
            self.count = 0

        def root_counts(self, _game):
            return (self.count,)

    class CountRollout:
        def __init__(self):
            self.tree = CountTree()
            self.template = object()
            self.seeds = []

        def simulate(self, *, seed):
            self.seeds.append(seed)
            self.tree.count += 1
            return seed % 17

    treatment = CountRollout()
    control = CountRollout()
    tr_rewards = run_repetition(
        treatment, root_id="fixture", repetition=2, simulations=512
    )
    cr_rewards = run_repetition(
        control, root_id="fixture", repetition=2, simulations=512
    )
    expected = [scenario_seed("fixture", 2, i) for i in range(512)]
    assert len(tr_rewards) == len(cr_rewards) == 512
    assert treatment.tree.count == control.tree.count == 512
    assert treatment.seeds == control.seeds == expected
