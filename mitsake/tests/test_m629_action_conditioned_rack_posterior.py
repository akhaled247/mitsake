from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m629_action_conditioned_rack_posterior import action_conditioned_leave_posterior
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


TEST_LEXICON = Lexicon(["AA", "AT", "TA", "CAT", "CATS", "SAT", "ACT", "TAR"])


def _game_with_playable_hidden_rack(seed: int) -> Game:
    game = Game.new(TEST_LEXICON, seed=seed)
    actor = 1 - game.turn
    old_rack = list(game.racks[actor])
    game.racks[actor] = []
    desired = [Tile(letter) for letter in "CATROES"]
    for tile in desired:
        index = next(i for i, candidate in enumerate(game.bag) if candidate.token() == tile.token())
        game.racks[actor].append(game.bag.pop(index))
    game.bag.extend(old_rack)
    game.assert_tile_invariant()
    return game


def test_posterior_uses_public_unseen_pool_and_normalizes_candidate_support():
    game = _game_with_playable_hidden_rack(629001)
    observer = game.turn
    actor = 1 - observer
    view = game.public_view(observer)
    move = generate_plays(game.board, game.racks[actor], game.lexicon)[0]

    result = action_conditioned_leave_posterior(view, move, TEST_LEXICON)

    assert abs(sum(result["prior"].values()) - 1.0) < 1e-12
    assert abs(sum(result["posterior"].values()) - 1.0) < 1e-12
    assert set(result["prior"]) == set(result["posterior"])
    assert result["candidate_pool_size"] == sum(view.unseen.values()) - len(move.placements)
    assert result["observed_log_likelihoods"]


def test_action_conditioning_changes_some_candidate_weights_deterministically():
    game = _game_with_playable_hidden_rack(629002)
    observer = game.turn
    actor = 1 - observer
    view = game.public_view(observer)
    move = generate_plays(game.board, game.racks[actor], game.lexicon)[0]

    first = action_conditioned_leave_posterior(view, move, TEST_LEXICON)
    second = action_conditioned_leave_posterior(view, move, TEST_LEXICON)

    assert first == second
    assert any(abs(first["prior"][token] - first["posterior"][token]) > 1e-12 for token in first["prior"])
