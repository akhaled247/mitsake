from __future__ import annotations

import json
import math
import random
from collections import Counter
from pathlib import Path

import pytest

from scrabble_engine.game import Game
from scrabble_engine.agents import GreedyAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m707_model import (
    mix_action_likelihoods,
    phase_temperature_mixture,
    profile_map_weights,
)
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.native_bridge import (
    native_softmax_action_probabilities_shared_superrack_multi_temperature,
)
from scrabble_engine.opponent_belief import (
    _move_likelihood,
    _move_likelihood_batch,
    update_rack_posterior,
)
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")


def _m704_freeze():
    path = AI_VAULT_ROOT / "experiments" / "M-704_selected_model_freeze.json"
    return json.loads(Path(path).read_text(encoding="utf-8"))


@pytest.mark.parametrize("profile", ["macondo-hasty", "macondo-simming"])
def test_m707_frozen_map_weights_and_phase_marginals_normalize(profile):
    weights = profile_map_weights(_m704_freeze(), profile)
    assert len(weights) == 25
    assert math.fsum(row["weight"] for row in weights) == pytest.approx(1.0, abs=1e-12)
    for phase in ("high_bag", "low_bag"):
        mixture = phase_temperature_mixture(weights, phase)
        assert all(temperature in (2.0, 3.0, 4.0, 6.0, 8.0) for temperature, _ in mixture)
        assert math.fsum(weight for _, weight in mixture) == pytest.approx(1.0, abs=1e-12)


def test_m707_map_weights_follow_frozen_equal_game_scores():
    freeze = _m704_freeze()
    profile = "macondo-hasty"
    record = freeze["profile_models"][profile]
    rows = record["fit"]["candidate_scores"]
    maximum = max(row["equal_game_log_likelihood"] for row in rows)
    raw = [
        math.exp(record["training_games"] * (row["equal_game_log_likelihood"] - maximum))
        for row in rows
    ]
    total = math.fsum(raw)
    expected = {
        tuple(row["temperatures"]): value / total
        for row, value in zip(rows, raw)
    }
    actual = {
        (int(row["high"]), int(row["low"])): row["weight"]
        for row in profile_map_weights(freeze, profile)
    }
    assert actual == pytest.approx(expected, abs=1e-14)


def test_m707_multi_temperature_native_batch_matches_independent_mixture():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(
        str(AI_VAULT_ROOT / "experiments" / "sample_opening.json"), lexicon
    )
    temperatures = (2.0, 3.0, 6.0, 8.0)
    mixture = ((2.0, 0.1), (3.0, 0.2), (6.0, 0.3), (8.0, 0.4))
    fixtures = [(opening.public_view(0), None)]
    duplicate = blank = None
    for seed in range(7071000, 7071500):
        game = Game.new(lexicon, seed=seed)
        view = game.public_view(0)
        rack_tokens = ["?" if tile.is_blank else tile.letter for tile in view.rack]
        plays = native_list_plays(view.board, view.rack, view.lexicon)
        if duplicate is None and len(set(rack_tokens)) < len(rack_tokens):
            duplicate = (view, plays[0])
        if blank is None and any(tile.is_blank for tile in view.rack):
            observed = next(
                (move for move in plays if any(place.is_blank for place in move.placements)),
                None,
            )
            if observed is not None:
                blank = (view, observed)
        if duplicate is not None and blank is not None:
            break
    assert duplicate is not None and blank is not None
    fixtures.extend((view, move) for view, move in (duplicate, blank))

    for view, required_move in fixtures:
        plays = native_list_plays(view.board, view.rack, view.lexicon)
        assert plays
        observed = required_move or plays[0]
        actual = _move_likelihood_batch(
            view.board,
            [list(view.rack)],
            observed,
            lexicon=view.lexicon,
            temperature=4.0,
            temperature_mixture=mixture,
        )[0]
        components = [
            _move_likelihood(
                view.board,
                list(view.rack),
                observed,
                lexicon=view.lexicon,
                temperature=temperature,
                normalized_softmax=True,
            )
            for temperature in temperatures
        ]
        expected = mix_action_likelihoods(components, temperatures, mixture)
        assert actual == pytest.approx(expected, abs=1e-12)


def test_m707_native_multi_temperature_chunks_large_superrack_exactly():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.load(
        str(AI_VAULT_ROOT / "experiments" / "sample_opening.json"), lexicon
    )
    view = game.public_view(0)
    observed = native_list_plays(view.board, view.rack, view.lexicon)[0]
    required = ["?" if p.is_blank else p.letter for p in observed.placements]
    remaining = ["?" if tile.is_blank else tile.letter for tile in view.rack]
    for token, count in view.unseen.items():
        remaining.extend([token] * count)
    for token in required:
        remaining.remove(token)
    rng = random.Random(7070317)
    racks = []
    for _ in range(64):
        tokens = required + rng.sample(remaining, 7 - len(required))
        racks.append([Tile("?", True) if token == "?" else Tile(token) for token in tokens])

    maxima = [0] * 27
    from scrabble_engine.tiles import LETTERS

    for rack in racks:
        counts = Counter("?" if tile.is_blank else tile.letter for tile in rack)
        vector = [counts[token] for token in (*LETTERS, "?")]
        maxima = [max(a, b) for a, b in zip(maxima, vector)]
    assert sum(maxima) > 15

    temperatures = (2.0, 4.0, 6.0)
    batch = native_softmax_action_probabilities_shared_superrack_multi_temperature(
        view.board, racks, observed, view.lexicon, temperatures
    )
    assert len(batch) == len(racks)
    for index in (0, 17, 63):
        independent = [
            _move_likelihood(
                view.board,
                racks[index],
                observed,
                lexicon=view.lexicon,
                temperature=temperature,
                normalized_softmax=True,
            )
            for temperature in temperatures
        ]
        assert batch[index][0] == pytest.approx(independent, abs=1e-12)


def test_m707_mixture_posterior_preserves_normalization_and_public_tile_counts():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=7070001)
    previous_view = game.public_view()
    own_move = GreedyAgent().choose(previous_view)
    game.apply(own_move)
    game.apply(GreedyAgent().choose(game.public_view()))
    current_view = game.public_view(previous_view.player)

    posterior = update_rack_posterior(
        previous_view,
        own_move,
        current_view,
        rng=random.Random(7070002),
        particle_budget=64,
        temperature=4.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        inference_batch_size=64,
        temperature_mixture=((2.0, 0.5), (6.0, 0.5)),
    )
    assert posterior.updated, posterior.fallback_reason
    assert posterior.particles
    assert sum(weight for _, weight in posterior.particles) == pytest.approx(1.0, abs=1e-10)
    for rack, _ in posterior.particles:
        counts = {}
        for token in rack:
            counts[token] = counts.get(token, 0) + 1
        assert all(count <= current_view.unseen[token] for token, count in counts.items())
