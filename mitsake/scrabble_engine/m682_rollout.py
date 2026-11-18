"""Common-random-number one-response Scrabble scenario sampler for M682."""
from __future__ import annotations

import hashlib
import random

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .moves import Move
from .tiles import Tile


def scenario_seed(root_id: str, repetition: int, scenario_index: int) -> int:
    material = f"mitsake:M682:scenario:{root_id}:{repetition}:{scenario_index}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def physical_scenario_assignment(unseen, rack_size: int, seed: int):
    """Uniformly permute physical unseen tiles into a hidden rack and ordered bag."""
    physical = [
        token
        for token, count in sorted(unseen.items())
        for _ in range(int(count))
    ]
    if not 0 <= rack_size <= len(physical):
        raise ValueError("invalid hidden rack size")
    random.Random(seed).shuffle(physical)
    return tuple(physical[:rack_size]), tuple(physical[rack_size:])


def one_response_reward(template, *, root_player: int, action: Move, seed: int) -> int:
    """Sample a physical unseen-tile permutation and play exactly one reply."""
    view = template.public_view(root_player)
    rack_size = view.opponent_rack_size
    opponent_tokens, bag_order = physical_scenario_assignment(
        view.unseen, rack_size, seed
    )
    game = _clone_for_search(template)
    game.racks[1 - root_player] = [
        Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
        for token in opponent_tokens
    ]
    game.bag = [
        Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
        for token in reversed(bag_order)
    ]
    game.assert_tile_invariant()
    initial_spread = view.scores[root_player] - view.scores[1 - root_player]
    game.apply(action)
    if not game.over:
        reply = GreedyAgent().choose(game.public_view(game.turn))
        game.apply(reply)
    return _utility(game, root_player) - initial_spread


def common_scenario_sample(template, *, root_player: int, actions, root_id: str,
                           repetition: int, arm: int, scenario_index: int) -> int:
    return one_response_reward(
        template,
        root_player=root_player,
        action=actions[arm],
        seed=scenario_seed(root_id, repetition, scenario_index),
    )
