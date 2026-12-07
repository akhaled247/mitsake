import ast
import copy
from collections import Counter
from pathlib import Path

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board, PREMIUMS
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import Lexicon, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value
from scrabble_engine.tiles import DISTRIBUTION, Tile


WORDS = Lexicon(
    ["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"]
)


def _view(board=None, rack_text="AEIRST?", lexicon=WORDS):
    board = board or Board()
    rack = tuple(Tile(ch) if ch != "?" else Tile("?", True) for ch in rack_text)
    unseen = Counter(DISTRIBUTION)
    for tile in rack:
        unseen[tile.token()] -= 1
    for row in board.grid:
        for tile in row:
            if tile is not None:
                unseen[tile.token()] -= 1
    unseen = Counter({token: count for token, count in unseen.items() if count > 0})
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=7,
        bag_count=sum(unseen.values()) - 7,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def _root_orbit(root_id):
    root = ast.literal_eval(root_id.replace("false", "False").replace("true", "True"))
    direct = tuple(sorted(tuple(item) for item in root))
    transpose = tuple(sorted((col, row, tile, blank) for row, col, tile, blank in root))
    return min(direct, transpose)


def _choose(view, symmetric):
    agent = SearchAgent(
        seed=3,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        decision_trace=True,
        search_depth2_symmetric_root_support=symmetric,
    )
    move = agent.choose(view)
    return move, agent.last_stats


def test_opening_treatment_fills_distinct_transpose_orbits_at_equal_work():
    view = _view()
    control_move, control = _choose(view, False)
    treatment_move, treatment = _choose(view, True)
    assert control_move is not None and treatment_move is not None
    control_roots = control.depth2_candidate_root_ids
    treatment_roots = treatment.depth2_candidate_root_ids
    assert len(control_roots) == len(treatment_roots) == 12, (control, treatment)
    assert len({_root_orbit(root) for root in control_roots}) < len(control_roots)
    assert len({_root_orbit(root) for root in treatment_roots}) == len(treatment_roots)
    assert sum(control.depth2_candidate_visits) == sum(treatment.depth2_candidate_visits)
    assert sum(control.depth2_candidate_visits) == 96
    assert not control.depth2_cap_hit and not treatment.depth2_cap_hit


def test_nwl23_union_wide_opening_preserves_baseline_root_count_at_equal_work():
    lexicon_path = Path(__file__).parents[1] / "lexicons" / "nwl23.txt"
    lexicon = get_cached_lexicon(str(lexicon_path))
    view = _view(rack_text="ADEILNO", lexicon=lexicon)
    control_move, control = _choose(view, False)
    treatment_move, treatment = _choose(view, True)
    control_roots = control.depth2_candidate_root_ids
    treatment_roots = treatment.depth2_candidate_root_ids
    control_orbits = {_root_orbit(root) for root in control_roots}
    treatment_orbits = {_root_orbit(root) for root in treatment_roots}
    legal = generate_plays(view.board, view.rack, lexicon)
    assert control_move is not None and treatment_move is not None
    assert control_move in legal and treatment_move in legal
    assert len(control_roots) > 12
    assert len(treatment_roots) == len(control_roots)
    assert len(treatment_orbits) == len(treatment_roots)
    assert not treatment_orbits <= control_orbits
    assert all(visit == 8 for visit in control.depth2_candidate_visits)
    assert all(visit == 8 for visit in treatment.depth2_candidate_visits)
    assert sum(control.depth2_candidate_visits) == sum(treatment.depth2_candidate_visits)
    assert sum(control.depth2_candidate_visits) == 8 * len(control_roots)
    assert not control.depth2_cap_hit and not treatment.depth2_cap_hit


def test_non_symmetric_board_root_support_is_exactly_unchanged():
    board = Board()
    board.grid[1][4] = Tile("Z")
    view = _view(board)
    _, control = _choose(view, False)
    _, treatment = _choose(view, True)
    assert control.depth2_candidate_root_ids == treatment.depth2_candidate_root_ids
    assert control.depth2_candidate_visits == treatment.depth2_candidate_visits


def test_transposed_opening_actions_have_equal_fixed_world_depth2_value():
    view = _view()
    moves = generate_plays(view.board, view.rack, WORDS)
    horizontal = next(move for move in moves if move.main_word == "AT" and move.direction == "H")
    transposed_key = tuple(
        sorted((placement.col, placement.row, placement.letter, placement.is_blank)
               for placement in horizontal.placements)
    )
    vertical = next(
        move
        for move in moves
        if tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))
        == transposed_key
    )
    assert vertical.main_word == horizontal.main_word
    assert vertical.words == horizontal.words
    assert vertical.score == horizontal.score
    assert sorted(p.is_blank for p in vertical.placements) == sorted(
        p.is_blank for p in horizontal.placements
    )
    sampled_opponent_rack = list("BCDFGHI")
    horizontal_value = native_diagnostic_depth2_trial_value(
        view, horizontal, sampled_opponent_rack, seed=99, transition="legacy"
    )
    vertical_value = native_diagnostic_depth2_trial_value(
        view, vertical, sampled_opponent_rack, seed=99, transition="legacy"
    )
    assert horizontal_value == vertical_value


def test_premium_layout_and_game_transition_are_transpose_equivariant():
    assert all(PREMIUMS[row][col] == PREMIUMS[col][row] for row in range(15) for col in range(15))
    original = Game.new(WORDS, seed=991)
    forced_rack = list(_view().rack)
    pool = list(original.bag) + list(original.racks[0])
    for wanted in forced_rack:
        index = next(i for i, tile in enumerate(pool) if tile.token() == wanted.token())
        pool.pop(index)
    original.racks[0] = forced_rack
    original.bag = pool
    original.assert_tile_invariant()
    transposed = copy.deepcopy(original)
    moves = generate_plays(original.board, tuple(original.racks[0]), WORDS)
    move = moves[0]
    target = tuple(
        sorted((placement.col, placement.row, placement.letter, placement.is_blank)
               for placement in move.placements)
    )
    mirror = next(
        candidate
        for candidate in moves
        if tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in candidate.placements))
        == target
    )
    original.apply(move)
    transposed.apply(mirror)
    original_cells = tuple(
        tuple(cell.token() if cell is not None else None for cell in row)
        for row in original.board.grid
    )
    transposed_cells = tuple(
        tuple(cell.token() if cell is not None else None for cell in row)
        for row in transposed.board.grid
    )
    assert transposed_cells == tuple(tuple(original_cells[col][row] for col in range(15)) for row in range(15))
    assert transposed.scores == original.scores
    assert transposed.racks == original.racks
    assert transposed.bag == original.bag
    assert transposed.turn == original.turn
    assert transposed.over == original.over
    assert transposed.end_reason == original.end_reason


def test_nwl23_opening_move_corpus_is_transpose_legal_and_score_equivalent():
    lexicon_path = Path(__file__).parents[1] / "lexicons" / "nwl23.txt"
    lexicon = get_cached_lexicon(str(lexicon_path))
    racks = ("AEIRST?", "EINRST?", "ADEILNO", "AEILNR?", "AEEINRT")
    for rack_text in racks:
        rack = tuple(Tile(ch) if ch != "?" else Tile("?", True) for ch in rack_text)
        board = Board()
        moves = generate_plays(board, rack, lexicon)
        lookup = {
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)): move
            for move in moves
        }
        assert moves
        for move in moves:
            key = tuple(
                sorted((p.col, p.row, p.letter, p.is_blank) for p in move.placements)
            )
            mirror = lookup[key]
            assert mirror.words == move.words
            assert mirror.main_word == move.main_word
            assert mirror.score == move.score
            assert sorted(p.is_blank for p in mirror.placements) == sorted(
                p.is_blank for p in move.placements
            )
