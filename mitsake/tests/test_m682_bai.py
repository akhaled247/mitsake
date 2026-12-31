from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from scrabble_engine.m675_exact_search import SearchBudget
from scrabble_engine.m682_bai import (
    confidence_bound_lucb,
    equal_allocation,
    max_play_score_upper_bound,
    reward_bounds,
)
from scrabble_engine.m682_oracle import multiset_partition_value, physical_index_rewards
from scrabble_engine.m682_rollout import one_response_reward, scenario_seed
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.tiles import Tile
from tests.abstract_inventory import repeated_a_game


def _tiny_template(bag_tokens=("B",)):
    lex = Lexicon(["A" * n for n in range(2, 16)])
    game = repeated_a_game(lex, seed=682, other="".join(bag_tokens))
    game.board.grid = [[None for _ in range(15)] for _ in range(15)]
    for row in range(6):
        game.board.grid[row] = [Tile("A") for _ in range(15)]
    game.board.grid[6][:5] = [Tile("A") for _ in range(5)]
    if len(bag_tokens) == 2:
        game.board.grid[6][4] = None
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.board.sync_placed_count()
    game.turn = 0
    game.scores = [20, 18]
    game.racks = [[Tile("A"), Tile("A")], [Tile("A"), Tile("A")]]
    game.bag = [Tile(token) for token in bag_tokens]
    game.assert_tile_invariant()
    return game


def test_m682_board_bound_contains_all_legal_scores_on_reachable_boards():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    for seed in range(682301, 682305):
        game = Game.new(lex, seed=seed)
        for _ in range(5):
            view = game.public_view(game.turn)
            plays = generate_plays(view.board, view.rack, lex)
            assert max((move.score for move in plays), default=0) <= max_play_score_upper_bound(view.board)
            game.apply(plays[0] if plays else pass_move())
            if game.over:
                break


def test_m682_reward_bounds_contain_physical_oracle_reward():
    template = _tiny_template()
    move = generate_plays(template.board, template.racks[0], template.lexicon)[0]
    low, high = reward_bounds(template.board, move)
    rewards = physical_index_rewards(template, root_player=0, action=move)
    assert rewards
    assert all(low <= value <= high for value in rewards)


def test_m682_physical_index_and_multiset_oracles_match():
    template = _tiny_template(("B", "C"))
    move = generate_plays(template.board, template.racks[0], template.lexicon)[0]
    from scrabble_engine.m682_oracle import physical_index_value
    physical = physical_index_value(template, root_player=0, action=move,
                                    budget=SearchBudget(max_expansions=1000))
    multiset = multiset_partition_value(
        template, root_player=0, action=move, budget=SearchBudget(max_expansions=1000)
    )
    assert physical == multiset


def test_m682_lucb_and_equal_allocation_spend_exact_fixed_budget():
    means = (0.0, 0.25, 0.5, 0.75)
    bounds = tuple((mean - 1.0, mean + 1.0) for mean in means)

    def sample(arm, scenario_index):
        return means[arm] + (-0.1 if scenario_index % 2 else 0.1)

    lucb = confidence_bound_lucb(4, sample, bounds, budget=64)
    uniform = equal_allocation(4, sample, budget=64)
    assert lucb.evaluations == uniform.evaluations == 64
    assert sum(lucb.sample_counts) == 64
    assert sum(uniform.sample_counts) == 64
    assert lucb.selected_arm == uniform.selected_arm == 3
    assert all(count >= 2 for count in lucb.sample_counts)


def test_m682_common_scenario_rollouts_are_repeatable_and_bounded():
    template = _tiny_template(("B", "C"))
    actions = generate_plays(template.board, template.racks[0], template.lexicon)[:8]
    assert len(actions) == 8
    for arm, action in enumerate(actions):
        low, high = reward_bounds(template.board, action)
        for index in range(8):
            seed = scenario_seed("test-root", 3, index)
            reward = one_response_reward(
                template, root_player=0, action=action, seed=seed
            )
            assert reward == one_response_reward(
                template, root_player=0, action=action, seed=seed
            )
            assert low <= reward <= high, (arm, index, reward, low, high)
