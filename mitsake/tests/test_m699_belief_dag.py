from fractions import Fraction

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m675_exact_search import (
    SearchBudget,
    WeightedState,
    _legal_actions,
    worlds_from_public_state,
)
from scrabble_engine.m698_search_audit import fixed_action_value as uncached_value
from scrabble_engine.m699_belief_dag import ExactBeliefDAGSolver
from scrabble_engine.tiles import Tile
from tests.abstract_inventory import repeated_a_game


def _synthetic_public_root():
    lexicon = Lexicon(["A" * n for n in range(2, 16)])
    game = repeated_a_game(lexicon, seed=699, other="ZQXJVKWB")
    game.board.grid = [[None for _ in range(15)] for _ in range(15)]
    for row in range(5):
        game.board.grid[row] = [Tile("A") for _ in range(15)]
    game.board.grid[5][:10] = [Tile("A") for _ in range(10)]
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.board.sync_placed_count()
    game.turn = 0
    game.scores = [13, 9]
    game.racks = [
        [Tile(letter) for letter in "ZQXJVKW"],
        [Tile("A") for _ in range(7)],
    ]
    game.bag = [Tile("B")]
    # The board contains 85 tiles; racks and bag bring the state to 100.
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.assert_tile_invariant()
    return game


def test_m699_dag_fixed_action_matches_uncached_exact_solver():
    template = _synthetic_public_root()
    states = worlds_from_public_state(template, root_player=0)
    assert len(states) == 2
    action = next(move for move in _legal_actions(template) if move.kind == "pass")
    reference = uncached_value(
        states, root_player=0, action=action,
        budget=SearchBudget(max_expansions=50_000),
    )
    solver = ExactBeliefDAGSolver(SearchBudget(max_expansions=50_000))
    treatment = solver.fixed_action_value(states, root_player=0, action=action)
    assert treatment == reference


def test_m699_normalized_cache_scales_exact_value_by_group_mass():
    template = _synthetic_public_root()
    states = worlds_from_public_state(template, root_player=0)
    solver = ExactBeliefDAGSolver(SearchBudget(max_expansions=50_000))
    full = solver._solve(states, root_player=0, remaining=1)
    half_mass = tuple(
        WeightedState(item.game, item.probability / 2) for item in states
    )
    half = solver._solve(half_mass, root_player=0, remaining=1)
    assert half == full / 2
    assert solver.stats.memo_hits >= 1


def test_m699_full_state_key_distinguishes_hidden_rack_assignments():
    template = _synthetic_public_root()
    states = worlds_from_public_state(template, root_player=0)
    solver = ExactBeliefDAGSolver(SearchBudget(max_expansions=50_000))
    keys = [solver._canonical_belief((state,), 0)[1] for state in states]
    assert keys[0] != keys[1]
