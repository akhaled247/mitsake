"""Regression for bagless opponent rack-out on the frozen depth-2 fixture.

Does not edit the immutable diagnostic script or its baseline JSON.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

import scrabble_native
from scripts.legacy_depth2_reply_rackout_diagnostic import (
    DIAGNOSTIC_RNG,
    JSON_OUT as BASELINE_JSON,
    build_fixture,
    native_key,
    sha256_file,
)
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, native_list_plays, pack_board_cells
from scrabble_engine.tiles import Tile

EXPECTED_SETTLED = -22.0
FROZEN_LEGACY_FALSE = -7.2


def _matrix(game, root, terminal_outplay_exact: bool):
    worlds = [[tile.token() for tile in game.racks[1]]]
    unseen = sorted(
        (token, int(count))
        for token, count in game.public_view().unseen.items()
        if count
    )
    return scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(game.board),
        _rack_counts(game.racks[0]),
        unseen,
        worlds,
        [native_key(root)],
        [random.Random(DIAGNOSTIC_RNG).getstate()],
        terminal_outplay_exact,
    )


def test_wrapper_settles_bagless_opponent_rackout_without_touching_baseline(tmp_path, monkeypatch):
    from scripts import legacy_depth2_reply_rackout_diagnostic as diag

    before = sha256_file(BASELINE_JSON)
    out = tmp_path / "legacy-depth2-reply-rackout-repair.json"
    monkeypatch.setattr(diag, "JSON_OUT", out)
    assert diag.main() == 0
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["native_legacy_depth2_value"] == pytest.approx(EXPECTED_SETTLED)
    assert payload["fixture"]["analytic_settled_spread"] == pytest.approx(EXPECTED_SETTLED)
    assert payload["values_match_settled_spread"] is True
    assert sha256_file(BASELINE_JSON) == before
    assert Path(diag.JSON_OUT) == out


def test_terminal_outplay_exact_false_preserves_frozen_legacy_value():
    game, lexicon = build_fixture()
    _ensure_trie(lexicon)
    roots = native_list_plays(game.board, game.racks[0], lexicon)
    assert len(roots) == 1
    matrix = _matrix(game, roots[0], False)
    assert matrix[0][0] == pytest.approx(FROZEN_LEGACY_FALSE)


def test_nonterminal_bag_tile_does_not_take_settled_spread():
    game, lexicon = build_fixture()
    dump_row, dump_col = 14, 0
    stolen = game.board.grid[dump_row][dump_col]
    assert stolen is not None
    game.board.grid[dump_row][dump_col] = None
    game.board.sync_placed_count()
    game.bag = [stolen]
    game.assert_tile_invariant()
    assert game.bag
    _ensure_trie(lexicon)
    roots = native_list_plays(game.board, game.racks[0], lexicon)
    assert len(roots) == 1
    after = game.board.copy()
    for item in roots[0].placements:
        after.place(item.row, item.col, Tile(item.letter, item.is_blank))
    replies = native_list_plays(after, game.racks[1], lexicon)
    assert replies
    assert all(len(move.placements) == len(game.racks[1]) for move in replies)
    exact = _matrix(game, roots[0], True)[0][0]
    legacy = _matrix(game, roots[0], False)[0][0]
    assert exact == pytest.approx(legacy)
    assert exact != pytest.approx(EXPECTED_SETTLED)

