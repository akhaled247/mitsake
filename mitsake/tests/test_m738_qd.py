from fractions import Fraction

import pytest

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m675_exact_search import (
    SearchBudget, observation_consistent_value, worlds_from_public_state,
)
from scrabble_engine.m738_exact import (
    exact_root_regret, observation_consistent_fixed_first_value,
)
from scrabble_engine.m738_analysis import paired_cell_bootstrap
from scrabble_engine.m738_discovery import (
    engine_row_to_exact_row, sample_pilot_worlds, select_qd_pairs,
)
from scrabble_engine.m738_oracle import fixed_first_action_physical_oracle
from scrabble_engine.m675_oracle import observation_consistent_oracle
from scrabble_engine.m738_qd import (
    MAPElitesRootArchive, RootCandidate, matched_random_controls, root_descriptor,
)
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, pass_move


def test_root_descriptors_cover_registered_bins_and_reject_out_of_scope():
    assert root_descriptor(bag_count=1, hidden_world_count=8, legal_play_count=12, board_occupancy=35) == (0, 0, 0, 0)
    assert root_descriptor(bag_count=2, hidden_world_count=32, legal_play_count=120, board_occupancy=36) == (1, 1, 2, 1)
    with pytest.raises(ValueError):
        root_descriptor(bag_count=3, hidden_world_count=8, legal_play_count=12, board_occupancy=0)


def test_map_elites_replaces_cell_elite_and_resolves_ties_by_root_id():
    cell = (0, 0, 0, 0)
    archive = MAPElitesRootArchive()
    assert archive.offer(RootCandidate((8, 0, 2), cell, 1.0, {"root": 2}))
    assert archive.offer(RootCandidate((8, 0, 1), cell, 1.0, {"root": 1}))
    assert not archive.offer(RootCandidate((8, 0, 3), cell, 1.0, {"root": 3}))
    assert archive.cells[cell].root_id == (8, 0, 1)
    assert archive.offer(RootCandidate((9, 0, 1), (1, 0, 0, 0), 0.5, {}))
    assert archive.coverage == 2
    with pytest.raises(RuntimeError, match="coverage gate"):
        archive.elites(minimum_cells=3)


def test_matched_controls_are_same_cell_nonelite_and_deterministic():
    cell_a, cell_b = (0, 0, 0, 0), (1, 0, 0, 0)
    candidates = [
        RootCandidate((10, 0, 1), cell_a, 2.0, "elite-a"),
        RootCandidate((10, 1, 1), cell_a, 1.0, "control-a1"),
        RootCandidate((10, 2, 1), cell_a, 0.5, "control-a2"),
        RootCandidate((11, 0, 1), cell_b, 1.0, "elite-b"),
        RootCandidate((11, 1, 1), cell_b, 0.0, "control-b"),
    ]
    elites = (candidates[0], candidates[3])
    first = matched_random_controls(elites, candidates, seed=11)
    again = matched_random_controls(elites, candidates, seed=11)
    assert first == again
    assert all(x.root_id != e.root_id and x.descriptor == e.descriptor for x, e in zip(first, elites))
    with pytest.raises(RuntimeError, match="no unmatched control"):
        matched_random_controls((candidates[3],), (candidates[3],), seed=11)


def test_m738_pilot_worlds_are_reproducible_and_inventory_safe():
    from collections import Counter
    unseen = Counter({"A": 4, "B": 4})
    worlds = sample_pilot_worlds(unseen, 7, root_id=(738, 0, 2))
    assert worlds == sample_pilot_worlds(unseen, 7, root_id=(738, 0, 2))
    assert len(worlds) == 8
    assert all(len(row["rack"]) == 7 and Counter(row["rack"]) <= unseen for row in worlds)
    assert len({row["evaluator_seed"] for row in worlds}) == 8


def test_pair_list_uses_cell_elites_and_same_cell_controls_before_exact_values():
    candidates = []
    root_index = 0
    for bag in range(2):
        for worlds in range(2):
            for branch in range(3):
                for occupancy in range(2):
                    cell = (bag, worlds, branch, occupancy)
                    for score in (0.25, 1.5):
                        candidates.append(RootCandidate(
                            (7381, 0, root_index), cell, score, {"public": root_index}
                        ))
                        root_index += 1
    selected = select_qd_pairs(candidates, minimum_cells=16, control_seed=7381901)
    assert selected["paired_cell_count"] == 24
    assert len(selected["pairs"]) == 24
    assert len(selected["pair_list_sha256"]) == 64
    for pair in selected["pairs"]:
        assert pair["elite_pilot_regret"] == 1.5
        assert tuple(pair["descriptor"]) == next(
            row.descriptor for row in candidates if list(row.root_id) == pair["elite_root_id"]
        )
        assert pair["control_root_id"] != pair["elite_root_id"]


def test_engine_row_conversion_preserves_public_fields():
    row = {
        "seed": 9, "player": 1, "scores_before": [12, 34],
        "consecutive_zeros_before": 2, "board_before": ["." * 15 for _ in range(15)],
        "acting_rack_before": ["A", "e"], "opponent_rack_size": 7,
        "bag_count_before": 2, "unseen_before": {"A": 3, "e": 6},
        "public_history": [{"notation": "A1"}],
    }
    exact = engine_row_to_exact_row(row)
    assert exact["source_seed"] == 9 and exact["player"] == 1
    assert exact["scores"] == [12, 34] and exact["rack"] == ["A", "e"]
    assert exact["bag_count"] == 2 and exact["board"][7][7] is None
    assert exact["unseen"] == {"A": 3, "e": 6}


def test_paired_cell_bootstrap_is_deterministic_and_equal_weighted():
    result = paired_cell_bootstrap([2.0, 4.0], [1.0, 1.0], resamples=2000, seed=17)
    assert result == paired_cell_bootstrap(
        [2.0, 4.0], [1.0, 1.0], resamples=2000, seed=17
    )
    assert result["cells"] == 2
    assert result["mean_delta"] == 2.0
    assert result["ci95_low"] == 1.0
    assert result["ci95_high"] == 3.0
    with pytest.raises(ValueError, match="equally sized"):
        paired_cell_bootstrap([1.0], [])


def _reachable_low_bag_root():
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=42)  # deterministic synthetic fixture; no experiment state is loaded
    greedy = GreedyAgent()
    while not game.over and len(game.bag) > 0:
        view = game.public_view()
        if 1 <= len(game.bag) <= 5:
            from scrabble_engine.m675_information_set import enumerate_hidden_worlds
            worlds = enumerate_hidden_worlds(
                view.unseen, opponent_rack_size=view.opponent_rack_size, bag_count=view.bag_count
            )
            if 2 <= len(worlds) <= 32:
                return game, worlds
        game.apply(greedy.choose(view))
    raise AssertionError("Tier 1 deterministic fixture did not reach a bounded low-bag root")


def _board_words(game):
    words = set()
    for row in range(15):
        for col in range(15):
            if game.board.grid[row][col] is None:
                continue
            if col == 0 or game.board.grid[row][col - 1] is None:
                index, token = col, ""
                while index < 15 and game.board.grid[row][index] is not None:
                    token += game.board.grid[row][index].letter
                    index += 1
                if len(token) > 1:
                    words.add(token)
            if row == 0 or game.board.grid[row - 1][col] is None:
                index, token = row, ""
                while index < 15 and game.board.grid[index][col] is not None:
                    token += game.board.grid[index][col].letter
                    index += 1
                if len(token) > 1:
                    words.add(token)
    return words


def test_fixed_first_action_oracle_matches_best_when_root_horizon_is_one():
    game, _ = _reachable_low_bag_root()
    root_player = game.turn
    full_lexicon = game.lexicon
    full_moves = generate_plays(game.board, game.racks[root_player], full_lexicon)
    champion_action = full_moves[0] if full_moves else pass_move()
    restricted_words = _board_words(game) | set(champion_action.words)
    game.lexicon = Lexicon(sorted(restricted_words), name="m738-fixed-action-test")
    states = worlds_from_public_state(game, root_player=root_player)
    for state in states:
        state.game.lexicon = game.lexicon
    assert sum((state.probability for state in states), Fraction()) == 1
    actions = tuple(generate_plays(game.board, game.racks[root_player], game.lexicon)) + (pass_move(),)
    assert champion_action in actions
    budget = SearchBudget(max_expansions=250_000, max_seconds=45.0)
    fixed_values = [
        observation_consistent_fixed_first_value(
            states, root_player=root_player, root_action=action, root_decisions=1, budget=budget
        )
        for action in actions
    ]
    unrestricted = observation_consistent_value(
        states, root_player=root_player, root_decisions=1, budget=budget
    )
    assert max(fixed_values) == unrestricted
    assert all(value <= unrestricted for value in fixed_values)
    two_ply_regret, best_two_ply, fixed_two_ply = exact_root_regret(
        states, root_player=root_player, champion_action=champion_action,
        root_decisions=2, budget=SearchBudget(max_expansions=250_000, max_seconds=45.0),
    )
    assert two_ply_regret == best_two_ply - fixed_two_ply
    assert two_ply_regret >= 0
    physical_fixed = fixed_first_action_physical_oracle(
        game, root_player=root_player, root_action=champion_action,
        budget=SearchBudget(max_expansions=250_000, max_seconds=45.0),
    )
    physical_best = observation_consistent_oracle(
        game, root_player=root_player,
        budget=SearchBudget(max_expansions=250_000, max_seconds=45.0),
    )
    assert physical_fixed == fixed_two_ply
    assert physical_best == best_two_ply
    with pytest.raises(ValueError, match="not legal"):
        observation_consistent_fixed_first_value(
            states, root_player=root_player, root_action=Move(kind="play"), root_decisions=1
        )
