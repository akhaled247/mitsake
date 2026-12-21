from __future__ import annotations

import random
from collections import Counter

import scrabble_native

from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.tiles import LETTERS, Tile


def _terminal_fixture():
    lexicon = Lexicon([
        "RETINAS", "AT", "TA", "ATE", "ETA", "RAT", "TAR", "ART", "AR", "ER",
        "RE", "IN", "IS", "AS", "SA", "AN", "NA", "ET", "TI", "IT", "NE", "EN",
        "SIN", "TIN", "RAN", "TEN", "NET", "SAT",
    ])
    rack = tuple(Tile(token) for token in "RETINAS")
    opponent = list("ATSREIN")
    view = PublicView(
        board=Board(), rack=rack, unseen=Counter(opponent), opponent_rack_size=7,
        bag_count=0, scores=(0, 0), player=0, lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE, consecutive_zeros=0,
    )
    plays = generate_plays(view.board, view.rack, lexicon)
    assert any(len(play.placements) == len(rack) for play in plays)
    _ensure_trie(lexicon)
    placements = [[
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in play.placements
    ] for play in plays]
    args = (
        pack_board_cells(view.board), _rack_counts(view.rack),
        sorted((key, int(value)) for key, value in view.unseen.items()),
        [opponent], placements, [random.Random(77).getstate()],
    )

    return view, plays, opponent, rack


def test_legacy_batch_terminal_toggle_matches_oracle_and_changes_synthetic_root_choice():
    view, plays, opponent, rack = _terminal_fixture()
    from scripts.m944_terminal_search_diagnostic import evaluate_modes
    before_values, corrected_values, old_wall, new_wall = evaluate_modes(view, plays, opponent, seed=77)
    assert old_wall >= 0 and new_wall >= 0

    opponent_face = sum(Tile(token).value for token in opponent)
    for play, old_value, new_value in zip(plays, before_values, corrected_values):
        if len(play.placements) == len(rack):
            assert new_value == play.score + 2 * opponent_face
        else:
            board_after = view.board.copy()
            for p in play.placements:
                board_after.place(p.row, p.col, Tile(p.letter, p.is_blank))
            replies = generate_plays(board_after, tuple(Tile(t) for t in opponent), view.lexicon)
            reply_score = max((reply.score for reply in replies), default=0)
            best_replies = [reply for reply in replies if reply.score == reply_score]
            outplay = [len(reply.placements) == len(opponent) for reply in best_replies]
            root_face = sum(t.value for t in rack) - sum(
                Tile(p.letter, p.is_blank).value for p in play.placements
            )
            settled = play.score - reply_score - 2 * root_face
            if outplay and all(outplay):
                assert new_value == settled
            elif any(outplay):
                assert new_value in (old_value, settled)
            else:
                assert new_value == old_value
    old_best = max(range(len(plays)), key=before_values.__getitem__)
    new_best = max(range(len(plays)), key=corrected_values.__getitem__)
    assert old_best != new_best
    assert len(plays[new_best].placements) == len(rack)
