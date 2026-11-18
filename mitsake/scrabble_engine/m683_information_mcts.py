"""Public-observation Monte Carlo tree statistics for M683 experiments."""
from __future__ import annotations

from dataclasses import dataclass, field
from math import inf, log, sqrt
from typing import Hashable, Sequence

from .game import Game
from .moves import Move


def public_observation_key(game: Game, root_player: int) -> tuple:
    """Return only the state visible to root at a decision node.

    In particular, the opponent rack and the order of the bag are absent.
    This is independently encoded rather than forwarding the M675 key.
    """
    board = tuple(
        tuple(None if cell is None else cell.token() for cell in row)
        for row in game.board.grid
    )
    history = tuple(
        (
            event["player"], event["notation"], event["score"],
            tuple(event["scores"]),
        )
        for event in game.history
    )
    return (
        board,
        tuple(game.scores),
        game.turn,
        tuple(sorted(tile.token() for tile in game.racks[root_player])),
        len(game.bag),
        game.consecutive_zeros,
        history,
        game.over,
        game.end_reason,
    )


def determinization_key(game: Game, root_player: int) -> tuple:
    """Return the public key plus hidden rack and ordered bag for PIMC control."""
    return (
        public_observation_key(game, root_player),
        tuple(sorted(tile.token() for tile in game.racks[1 - root_player])),
        tuple(tile.token() for tile in game.bag),
    )


@dataclass(slots=True)
class ActionStatistics:
    visits: int = 0
    value_sum: float = 0.0

    @property
    def mean(self) -> float:
        return self.value_sum / self.visits if self.visits else 0.0


@dataclass(slots=True)
class InformationNode:
    actions: tuple[Move, ...]
    statistics: list[ActionStatistics] = field(init=False)

    def __post_init__(self) -> None:
        if not self.actions:
            raise ValueError("an information node needs at least one action")
        self.statistics = [ActionStatistics() for _ in self.actions]


class PublicInformationMCTS:
    """MCTS action statistics keyed by public observations or hidden worlds.

    `omniscient_control=True` changes only the node key, making a diagnostic
    determinization/PIMC control. The caller supplies legal supports and
    backpropagates the rollout return along its selected node/action path.
    """

    def __init__(self, *, root_player: int, omniscient_control: bool = False):
        if root_player not in (0, 1):
            raise ValueError("root_player must be 0 or 1")
        self.root_player = root_player
        self.omniscient_control = omniscient_control
        self.nodes: dict[Hashable, InformationNode] = {}

    def key(self, game: Game) -> tuple:
        if self.omniscient_control:
            return determinization_key(game, self.root_player)
        return public_observation_key(game, self.root_player)

    def select(self, game: Game, actions: Sequence[Move]) -> tuple[tuple, Move]:
        if game.turn != self.root_player:
            raise ValueError("MCTS may select only at a root-player decision node")
        key = self.key(game)
        support = tuple(actions)
        node = self.nodes.get(key)
        if node is None:
            node = InformationNode(support)
            self.nodes[key] = node
        elif node.actions != support:
            raise ValueError("legal action support changed for an existing information node")

        total_visits = sum(stat.visits for stat in node.statistics)
        for index, stat in enumerate(node.statistics):
            if stat.visits == 0:
                return key, node.actions[index]
        if total_visits <= 0:
            raise AssertionError("visited action statistics have a zero total")
        scores = [
            stat.mean + sqrt(2.0 * log(total_visits) / stat.visits)
            for stat in node.statistics
        ]
        best_index = max(range(len(scores)), key=lambda i: (scores[i], -i))
        return key, node.actions[best_index]

    def backpropagate(self, path: Sequence[tuple[tuple, Move]], reward: float) -> None:
        """Add one rollout return to every selected action on the trajectory."""
        for key, action in path:
            node = self.nodes.get(key)
            if node is None:
                raise KeyError("rollout path references an unknown information node")
            try:
                index = node.actions.index(action)
            except ValueError as exc:
                raise ValueError("rollout path action is outside frozen node support") from exc
            stat = node.statistics[index]
            stat.visits += 1
            stat.value_sum += float(reward)

    def recommend(self, game: Game) -> Move:
        node = self.nodes.get(self.key(game))
        if node is None or not any(stat.visits for stat in node.statistics):
            raise ValueError("cannot recommend before a root rollout")
        index = max(
            range(len(node.actions)),
            key=lambda i: (node.statistics[i].mean, -i),
        )
        return node.actions[index]

    def root_counts(self, game: Game) -> tuple[int, ...]:
        node = self.nodes.get(self.key(game))
        return tuple(stat.visits for stat in node.statistics) if node else ()
