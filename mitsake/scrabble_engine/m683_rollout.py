"""Two-root-decision physical-world rollout for M683 search diagnostics."""
from __future__ import annotations

import hashlib
import random
from collections import Counter

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .evaluate import equity
from .game import Game
from .m683_information_mcts import PublicInformationMCTS, public_observation_key
from .moves import Move, generate_plays, pass_move, tie_key
from .tiles import Tile


def scenario_seed(root_id: str, repetition: int, simulation_index: int) -> int:
    material = f"mitsake:M683:physical-world:{root_id}:{repetition}:{simulation_index}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def physical_assignment(unseen, rack_size: int, seed: int):
    physical = [
        token
        for token, count in sorted(unseen.items())
        for _ in range(int(count))
    ]
    if not 0 <= rack_size <= len(physical):
        raise ValueError("invalid hidden rack size")
    random.Random(seed).shuffle(physical)
    return tuple(physical[:rack_size]), tuple(physical[rack_size:])


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def top_equity_support(game: Game, count: int = 4) -> tuple[Move, ...]:
    rack = game.racks[game.turn]
    plays = generate_plays(game.board, rack, game.lexicon)
    ranked = sorted(
        plays,
        key=lambda move: (
            equity(game.board, rack, move, lexicon_name=game.lexicon.name),
            move.score,
            tie_key(move),
        ),
        reverse=True,
    )
    return tuple(ranked[:count]) if ranked else (pass_move(),)


class PublicObservationRollout:
    """Accumulate shared or per-determinization MCTS statistics over rollouts."""

    def __init__(self, template: Game, *, root_player: int,
                 root_actions: tuple[Move, ...], tree: PublicInformationMCTS):
        if template.turn != root_player:
            raise ValueError("template must be at the root player's decision")
        if not root_actions:
            raise ValueError("root action support cannot be empty")
        self.template = template
        self.root_player = root_player
        self.root_actions = tuple(root_actions)
        self.tree = tree
        self.greedy = GreedyAgent()
        self.reply_cache: dict[tuple, Move] = {}
        self.second_support_cache: dict[tuple, tuple[Move, ...]] = {}

    def _greedy_reply(self, game: Game) -> Move:
        board = tuple(
            tuple(None if cell is None else cell.token() for cell in row)
            for row in game.board.grid
        )
        key = (
            board,
            tuple(sorted(tile.token() for tile in game.racks[game.turn])),
            len(game.bag),
        )
        if key not in self.reply_cache:
            self.reply_cache[key] = self.greedy.choose(game.public_view(game.turn))
        return self.reply_cache[key]

    def _second_support(self, game: Game) -> tuple[Move, ...]:
        key = public_observation_key(game, self.root_player)
        if key not in self.second_support_cache:
            actions = generate_plays(game.board, game.racks[game.turn], game.lexicon)
            actions.append(pass_move())
            self.second_support_cache[key] = tuple(actions)
        return self.second_support_cache[key]

    def simulate(self, *, seed: int) -> int:
        root_key, root_action = self.tree.select(self.template, self.root_actions)
        view = self.template.public_view(self.root_player)
        opponent_tokens, bag_order = physical_assignment(
            view.unseen, view.opponent_rack_size, seed
        )
        game = _clone_for_search(self.template)
        game.racks[1 - self.root_player] = [_tile(token) for token in opponent_tokens]
        game.bag = [_tile(token) for token in reversed(bag_order)]
        game.assert_tile_invariant()

        initial_spread = view.scores[self.root_player] - view.scores[1 - self.root_player]
        path = [(root_key, root_action)]
        game.apply(root_action)
        if not game.over:
            game.apply(self._greedy_reply(game))

        if not game.over and game.turn == self.root_player:
            second_support = self._second_support(game)
            second_key, second_action = self.tree.select(game, second_support)
            path.append((second_key, second_action))
            game.apply(second_action)

        reward = _utility(game, self.root_player) - initial_spread
        self.tree.backpropagate(path, reward)
        return reward


def run_repetition(
    rollout: PublicObservationRollout,
    *,
    root_id: str,
    repetition: int,
    simulations: int = 512,
) -> tuple[int, ...]:
    """Run a frozen number of deterministically indexed full-world samples."""
    if simulations <= 0:
        raise ValueError("simulation count must be positive")
    before = sum(rollout.tree.root_counts(rollout.template))
    rewards = tuple(
        rollout.simulate(seed=scenario_seed(root_id, repetition, index))
        for index in range(simulations)
    )
    counts = rollout.tree.root_counts(rollout.template)
    if sum(counts) - before != simulations:
        raise AssertionError("M683 root simulation budget mismatch")
    return rewards
