"""Foundational integrity regression tests (FOUND-INFO/ATOM/INV)."""
from __future__ import annotations

from collections import Counter
import random

import pytest

from tests.physical_fixtures import reduce_bag

from scrabble_engine.agents import _sample_tiles
from scrabble_engine.game import ENDGAME_DOUBLE, Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m692_public_data import deserialize_view, serialize_view
from scrabble_engine.moves import Move, placements_from_word
from scrabble_engine.rules import IllegalMove
from scrabble_engine.tiles import DISTRIBUTION, Tile

WORDS = Lexicon(["AT", "TA", "CAT", "HAT", "ACT", "AA", "HI"])


def _state(game: Game) -> dict:
    return game.to_dict()


def _absent_token(game: Game) -> str:
    present = {tile.token() for tile in game.racks[0]}
    for token in [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "?"]:
        if token not in present:
            return token
    raise AssertionError("no absent token")


def _play_center_word(game: Game, word: str) -> None:
    direction, placements = placements_from_word(game.board, "8H", word)
    game.apply(Move(kind="play", placements=tuple(placements), direction=direction))


def test_public_view_unseen_is_canonical_and_derived_from_physical_inventory():
    game = Game.new(WORDS, seed=7)
    _play_center_word(game, "AT")
    view = game.public_view(0)
    expected = Counter(DISTRIBUTION)
    for row in game.board.grid:
        for tile in row:
            if tile is not None:
                expected["?" if tile.is_blank else tile.letter] -= 1
    for tile in game.racks[0]:
        expected["?" if tile.is_blank else tile.letter] -= 1
    expected = Counter({key: count for key, count in sorted(expected.items()) if count > 0})
    assert view.unseen == expected
    assert list(view.unseen.items()) == sorted(view.unseen.items())
    assert sum(view.unseen.values()) == len(game.racks[1]) + len(game.bag)


def test_public_view_invariant_under_hidden_allocation_permutation():
    game = Game.new(WORDS, seed=7)
    _play_center_word(game, "AT")
    live = game.public_view(0)
    permuted = Game.from_dict(game.to_dict(), WORDS)
    hidden = permuted.racks[1] + permuted.bag
    rack_size = len(permuted.racks[1])
    rotated = hidden[1:] + hidden[:1]
    permuted.racks[1] = rotated[:rack_size]
    permuted.bag = rotated[rack_size:]
    permuted.assert_tile_invariant()
    permuted_view = permuted.public_view(0)
    assert serialize_view(permuted_view) == serialize_view(live)
    assert list(permuted_view.unseen.items()) == list(live.unseen.items())


def test_sampling_is_invariant_to_unseen_mapping_order():
    ordered = {"A": 1, "E": 2, "S": 1, "?": 1}
    reordered = {"?": 1, "S": 1, "A": 1, "E": 2}
    for size in range(0, 7):
        rng_a = random.Random(99)
        rng_b = random.Random(99)
        tokens_a = [tile.token() for tile in _sample_tiles(ordered, size, rng_a)]
        tokens_b = [tile.token() for tile in _sample_tiles(reordered, size, rng_b)]
        assert tokens_a == tokens_b
        assert rng_a.getstate() == rng_b.getstate()


def test_public_deserialization_canonicalizes_unseen_order():
    game = Game.new(WORDS, seed=7)
    _play_center_word(game, "AT")
    serialized = serialize_view(game.public_view())
    reversed_unseen = {
        key: serialized["unseen"][key]
        for key in reversed(list(serialized["unseen"]))
    }
    deserialized = deserialize_view({**serialized, "unseen": reversed_unseen}, WORDS)
    assert list(deserialized.unseen.items()) == sorted(deserialized.unseen.items())
    assert serialize_view(deserialized) == serialized


def test_rejected_exchange_with_absent_second_tile_is_atomic():
    game = Game.new(WORDS, seed=5)
    present = game.racks[0][0].token()
    absent = _absent_token(game)
    before = _state(game)
    with pytest.raises(IllegalMove, match="rack does not have"):
        game.apply(Move(kind="exchange", exchange=(present, absent)))
    assert _state(game) == before


def test_rejected_exchange_empty_and_short_bag_are_atomic():
    game = Game.new(WORDS, seed=5)
    before = _state(game)
    with pytest.raises(IllegalMove, match="at least one"):
        game.apply(Move(kind="exchange", exchange=()))
    assert _state(game) == before

    short = Game.new(WORDS, seed=5)
    reduce_bag(short, 6)
    before_short = _state(short)
    with pytest.raises(IllegalMove, match="7"):
        short.apply(Move(kind="exchange", exchange=(short.racks[0][0].token(),)))
    assert _state(short) == before_short


def test_rejected_play_and_unknown_move_are_atomic():
    game = Game.new(WORDS, seed=4)
    direction, placements = placements_from_word(game.board, "8H", "QQ")
    before = _state(game)
    with pytest.raises(IllegalMove):
        game.apply(Move(kind="play", placements=tuple(placements), direction=direction))
    assert _state(game) == before
    with pytest.raises(IllegalMove, match="unknown move kind"):
        game.apply(Move(kind="teleport"))
    assert _state(game) == before


def test_match_margin_weight_is_scoped_to_linear_spread_depth2():
    from scrabble_engine.agents import SearchAgent

    with pytest.raises(ValueError, match="match_margin_weight"):
        SearchAgent(rollout_depth=1, match_margin_weight=0.05)
    with pytest.raises(ValueError, match="match_margin_weight"):
        SearchAgent(
            rollout_depth=2,
            candidate_pool="equity_score_union",
            depth2_objective="win_prob",
            match_margin_weight=0.05,
        )
    agent = SearchAgent(
        rollout_depth=2,
        candidate_pool="equity_score_union",
        match_margin_weight=0.05,
    )
    assert agent.match_margin_weight == 0.05


def test_invalid_depth2_config_does_not_leak_thread_config_to_later_agent(monkeypatch):
    pytest.importorskip("scrabble_native")
    import random

    import scrabble_native
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import _rack_counts
    from scrabble_engine.native_bridge import (
        _ensure_trie,
        pack_board_cells,
        pack_cross_masks,
    )

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = Lexicon(["AT", "TA", "CAT", "HAT", "ACT", "AA", "HI"])
    game = Game.new(lex, seed=7)
    view = game.public_view(0)
    _ensure_trie(view.lexicon)
    unseen = sorted(
        (str(letter), int(count))
        for letter, count in view.unseen.items()
        if int(count) > 0
    )

    def later_depth1_choice():
        agent = SearchAgent(
            seed=101,
            candidates=2,
            trials=2,
            rollout_depth=1,
            exact_endgame=False,
            total_decision_deadline_ms=5000.0,
            search_decision_deadline_reserve_ms=0.0,
        )
        move = agent.choose(view)
        return move.placement_key(), agent.rng.getstate()

    isolated = later_depth1_choice()
    rng = random.Random(21)
    with pytest.raises(ValueError, match="symmetric_root_support"):
        scrabble_native.search_choose_depth2(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            pack_cross_masks(view.board, view.lexicon),
            unseen,
            view.opponent_rack_size,
            view.bag_count,
            4,
            2,
            1200.0,
            True,
            rng.getstate(),
            candidate_pool="equity",
            symmetric_root_support=True,
            partial_opponent_rack_draw=True,
            diagnostic_stage_timing=True,
            parallel_inner_movegen=True,
            bingo_quiescence_extension=True,
            bingo_threat_extension=True,
            lead_flip_extension=True,
            incremental_cross_masks=True,
        )
    assert later_depth1_choice() == isolated


def test_over_game_actions_are_rejected_atomically():
    game = Game.new(WORDS, seed=1)
    game.over = True
    before = _state(game)
    for move in (Move(kind="pass"), Move(kind="exchange", exchange=("A",))):
        with pytest.raises(IllegalMove, match="game is over"):
            game.apply(move)
        assert _state(game) == before


def test_unknown_endgame_mode_rejected_at_construction():
    with pytest.raises(ValueError, match="endgame mode"):
        Game.new(WORDS, seed=1, endgame_mode="bogus")
    assert ENDGAME_DOUBLE == "wespa_double"
    data = Game.new(WORDS, seed=1).to_dict()
    data["endgame_mode"] = "bogus"
    with pytest.raises(ValueError, match="endgame mode"):
        Game.from_dict(data, WORDS)


def test_exact_tile_distribution_invariant_rejects_letter_substitution():
    game = Game.new(WORDS, seed=1)
    for rack in game.racks:
        for index, tile in enumerate(rack):
            if tile.is_blank:
                continue
            replacement = "Z" if tile.letter != "Z" else "A"
            rack[index] = Tile(replacement)
            with pytest.raises(RuntimeError, match="tile invariant broken"):
                game.assert_tile_invariant()
            return
    raise AssertionError("no nonblank tile in initial racks")


def test_deserialization_rejects_corrupted_tile_distribution():
    game = Game.new(WORDS, seed=1)
    data = game.to_dict()
    original = data["racks"][0][0]
    data["racks"][0][0] = "Z" if original != "Z" else "A"
    with pytest.raises(RuntimeError, match="tile invariant broken"):
        Game.from_dict(data, WORDS)
