from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m628_shared_history_search import (
    analyze_shared_information_group,
    evaluate_action_one_reply,
    make_alternate_worlds,
    public_observation_key,
)
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import all_actions
from scrabble_engine.tiles import Tile


TEST_LEXICON = Lexicon(["AA", "AT", "TA", "CAT", "CATS", "SAT", "ACT"])


def test_alternate_worlds_conserve_tiles_unseen_and_common_draw_suffix():
    game = Game.new(TEST_LEXICON, seed=628001)

    worlds, audit = make_alternate_worlds(
        game, proposal_seed=628002, max_alternatives=12, proposal_cap=100
    )

    assert len(worlds) >= 2
    assert audit["actual_worlds"] == 1
    assert audit["alternative_worlds"] == len(worlds) - 1
    assert len({tuple(sorted(t.token() for t in world.racks[1 - world.turn])) for world in worlds}) == len(worlds)
    for world in worlds:
        world.assert_tile_invariant()
        assert public_observation_key(world, game.turn) == public_observation_key(game, game.turn)
        assert world.bag[-14:] == game.bag[-14:]
        assert Counter(world.public_view(game.turn).unseen) == Counter(game.public_view(game.turn).unseen)


def test_one_reply_value_is_legal_deterministic_and_does_not_mutate_input():
    game = Game.new(TEST_LEXICON, seed=628003)
    action = all_actions(game.board, game.racks[game.turn], game.lexicon, len(game.bag))[0]
    before = game.to_dict()

    first = evaluate_action_one_reply(game, game.turn, action)
    second = evaluate_action_one_reply(game, game.turn, action)

    assert isinstance(first, int)
    assert first == second
    assert game.to_dict() == before


def test_shared_information_gap_is_nonnegative_and_reports_full_support():
    game = Game.new(TEST_LEXICON, seed=628004)
    worlds, _ = make_alternate_worlds(
        game, proposal_seed=628005, max_alternatives=5, proposal_cap=50
    )

    result = analyze_shared_information_group(worlds, game.turn)

    assert result["status"] == "ANALYZED"
    assert result["world_count"] == len(worlds)
    assert result["action_count"] == len(
        all_actions(game.board, game.racks[game.turn], game.lexicon, len(game.bag))
    )
    assert result["clairvoyance_gap"] >= 0
