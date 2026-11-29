"""Research primitives for shared statistics over Scrabble information sets."""
from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass, field
from typing import Hashable


@dataclass(frozen=True, slots=True)
class InformationStateKey:
    board: tuple[str, ...]
    own_rack: tuple[str, ...]
    unseen: tuple[tuple[str, int], ...]
    opponent_rack_size: int
    bag_count: int
    scores: tuple[int, int]
    player: int
    endgame_mode: str
    consecutive_zeros: int


def information_state_key(view) -> InformationStateKey:
    """Build a key only from observations available to the acting player."""
    board = tuple(
        "" if tile is None else tile.token()
        for row in view.board.grid
        for tile in row
    )
    rack = tuple(sorted(tile.token() for tile in view.rack))
    unseen_items = []
    for token, count in view.unseen.items():
        count = int(count)
        if count < 0:
            raise ValueError("unseen tile counts cannot be negative")
        if count:
            unseen_items.append((str(token), count))
    unseen = tuple(sorted(unseen_items))
    if sum(count for _, count in unseen) != view.opponent_rack_size + view.bag_count:
        raise ValueError("public unseen count disagrees with rack and bag sizes")
    return InformationStateKey(
        board=board,
        own_rack=rack,
        unseen=unseen,
        opponent_rack_size=int(view.opponent_rack_size),
        bag_count=int(view.bag_count),
        scores=(int(view.scores[0]), int(view.scores[1])),
        player=int(view.player),
        endgame_mode=str(view.endgame_mode),
        consecutive_zeros=int(view.consecutive_zeros),
    )


@dataclass(slots=True)
class InformationSetNode:
    actions: tuple[Hashable, ...]
    visits: dict[Hashable, int] = field(init=False)
    value_sums: dict[Hashable, float] = field(init=False)

    def __post_init__(self) -> None:
        if not self.actions or len(set(self.actions)) != len(self.actions):
            raise ValueError("information-set actions must be nonempty and unique")
        self.visits = dict.fromkeys(self.actions, 0)
        self.value_sums = dict.fromkeys(self.actions, 0.0)

    def select_ucb(self, exploration: float = math.sqrt(2.0)) -> Hashable:
        if not math.isfinite(exploration) or exploration < 0:
            raise ValueError("exploration must be finite and nonnegative")
        for action in self.actions:
            if self.visits[action] == 0:
                return action
        total = sum(self.visits.values())
        log_total = math.log(max(1, total))
        return max(
            self.actions,
            key=lambda action: (
                self.value_sums[action] / self.visits[action]
                + exploration * math.sqrt(log_total / self.visits[action]),
                -self.actions.index(action),
            ),
        )

    def update(self, action: Hashable, reward: float) -> None:
        if action not in self.visits or not math.isfinite(reward):
            raise ValueError("unknown action or non-finite reward")
        self.visits[action] += 1
        self.value_sums[action] += float(reward)


class InformationSetTable:
    """Share node statistics across worlds with identical player observations."""

    def __init__(self) -> None:
        self._nodes: dict[InformationStateKey, InformationSetNode] = {}

    def node_for(self, view, actions) -> InformationSetNode:
        key = information_state_key(view)
        action_tuple = tuple(actions)
        node = self._nodes.get(key)
        if node is None:
            node = InformationSetNode(action_tuple)
            self._nodes[key] = node
        elif node.actions != action_tuple:
            raise ValueError("same information state produced a different legal action list")
        return node

    def __len__(self) -> int:
        return len(self._nodes)


def sample_hidden_rack(unseen: Counter, rack_size: int, rng: random.Random) -> tuple[Counter, Counter]:
    """Sample physical tile faces without replacement; return rack and bag counts."""
    if rack_size < 0 or rack_size > sum(unseen.values()):
        raise ValueError("opponent rack size is outside the unseen pool")
    if any(int(count) < 0 for count in unseen.values()):
        raise ValueError("unseen tile counts cannot be negative")
    physical = [token for token, count in sorted(unseen.items()) for _ in range(int(count))]
    chosen = rng.sample(physical, rack_size)
    rack = Counter(chosen)
    bag = Counter(unseen) - rack
    if rack + bag != Counter(unseen) or sum(rack.values()) != rack_size:
        raise AssertionError("sampled hidden split violated public tile accounting")
    return rack, bag
