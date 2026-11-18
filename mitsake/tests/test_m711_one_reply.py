from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m709_one_reply import analyze_public_view_one_reply
from scrabble_engine.m711_one_reply import analyze_public_view_one_reply_batched
from scrabble_engine.tiles import Tile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from m711_collect_states import collect_game

pytest.importorskip("scrabble_native")


def _fixture_view():
    lexicon = Lexicon(["AT", "TA", "AS", "SA", "ATE", "EAT", "TEA"])
    game = Game.new(lexicon, seed=711001)
    view = game.public_view(0)
    view.board = Board()
    view.rack = (Tile("A"), Tile("T"), Tile("S"))
    view.unseen = Counter({"A": 1, "E": 1, "S": 1})
    view.opponent_rack_size = 1
    view.bag_count = 2
    return game, view


def _action_id(move):
    return tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))


def test_m711_batched_max_reply_matches_exact_list_ranker():
    game, view = _fixture_view()
    before = view.board.fingerprint()
    reference = analyze_public_view_one_reply(view)
    treatment = analyze_public_view_one_reply_batched(view)
    assert treatment.hidden_world_count == reference.hidden_world_count
    assert treatment.legal_root_count == reference.legal_root_count
    assert treatment.world_reply_expansions == reference.world_reply_expansions
    assert [_action_id(value.action) for value in treatment.ranking] == [
        _action_id(value.action) for value in reference.ranking
    ]
    assert [value.expected_spread for value in treatment.ranking] == pytest.approx(
        [value.expected_spread for value in reference.ranking], abs=1e-12
    )
    assert view.board.fingerprint() == before
    game.assert_tile_invariant()


def test_m711_batched_reply_rejects_unregistered_bag_phase():
    _, view = _fixture_view()
    view.bag_count = 4
    with pytest.raises(ValueError, match="bag sizes 1-3"):
        analyze_public_view_one_reply_batched(view)


def test_m711_collector_captures_at_most_one_root_per_game():
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    count = collect_game(7110991, lexicon, rows)
    assert count in (0, 1)
    assert len(rows) == count
