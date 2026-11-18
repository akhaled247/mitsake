"""Exact normalized-belief DAG solver for M699, isolated from production."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from time import monotonic

from .agents import GreedyAgent
from .endgame import _utility
from .m675_exact_search import (
    SearchBudget,
    WeightedState,
    _apply_with_chance,
    _legal_actions,
    _search_key,
    root_observation_key,
    worlds_from_public_state,
)
from .moves import Move


@dataclass(slots=True)
class BeliefDAGStats:
    recursive_calls: int = 0
    memo_hits: int = 0
    memo_misses: int = 0
    grouped_states: int = 0
    key_states: int = 0


def _history_key(game) -> tuple:
    return tuple(
        (row["player"], row["notation"], row["score"], tuple(row["scores"]))
        for row in game.history
    )


def _full_state_key(game, root_player: int) -> tuple:
    """Exact future-relevant state; bag and racks are canonical multisets."""
    return (
        game.lexicon.cache_token(),
        tuple(tuple(None if cell is None else cell.token() for cell in row)
              for row in game.board.grid),
        tuple(tuple(sorted(tile.token() for tile in rack)) for rack in game.racks),
        tuple(sorted(tile.token() for tile in game.bag)),
        tuple(game.scores), game.turn, game.consecutive_zeros,
        game.over, game.end_reason, game.endgame_mode,
        _history_key(game), root_player,
    )


class ExactBeliefDAGSolver:
    """Memoize exact continuation values by normalized information state.

    Cache hits scale the cached conditional expectation by the current group's
    total probability mass. The cache stores no approximate values or bounds.
    """

    def __init__(self, budget: SearchBudget | None = None) -> None:
        self.budget = budget or SearchBudget()
        self.stats = BeliefDAGStats()
        self._memo: dict[tuple, Fraction] = {}
        self._greedy = GreedyAgent()
        self._greedy_cache: dict[tuple, Move] = {}
        self._legal_cache: dict[tuple, tuple[Move, ...]] = {}
        self._group_ticks = 0

    def _checkpoint(self) -> None:
        """Enforce wall/RSS limits during large grouping/key-building passes."""
        if (self.budget.started
                and monotonic() - self.budget.started > self.budget.max_seconds):
            raise TimeoutError("M699 exact wall cap exceeded")
        self._group_ticks += 1
        if self._group_ticks % 64 == 0:
            try:
                import psutil
            except ImportError as exc:
                raise RuntimeError("M699 memory cap requires psutil") from exc
            if psutil.Process().memory_info().rss > self.budget.max_rss_bytes:
                raise MemoryError("M699 exact RSS cap exceeded")

    def _group(self, states: tuple[WeightedState, ...], root_player: int):
        groups: dict[tuple, list[WeightedState]] = {}
        for item in states:
            self._checkpoint()
            self.stats.grouped_states += 1
            key = root_observation_key(item.game, root_player)
            groups.setdefault(key, []).append(item)
        return tuple(tuple(group) for group in groups.values())

    def _canonical_belief(self, group: tuple[WeightedState, ...], root_player: int):
        mass = sum((item.probability for item in group), Fraction())
        if mass <= 0:
            raise ValueError("belief group must have positive probability mass")
        aggregate: Counter = Counter()
        for item in group:
            self._checkpoint()
            self.stats.key_states += 1
            aggregate[_full_state_key(item.game, root_player)] += item.probability
        distribution = tuple(sorted(
            ((state, probability / mass) for state, probability in aggregate.items()),
            key=lambda entry: repr(entry[0]),
        ))
        observation = root_observation_key(group[0].game, root_player)
        return mass, (root_player, observation, distribution)

    def _greedy_move(self, game) -> Move:
        key = _search_key(game)
        if key not in self._greedy_cache:
            self._greedy_cache[key] = self._greedy.choose(game.public_view(game.turn))
        return self._greedy_cache[key]

    def _solve(self, group: tuple[WeightedState, ...], root_player: int,
               remaining: int) -> Fraction:
        self.stats.recursive_calls += 1
        self._checkpoint()
        mass, belief = self._canonical_belief(group, root_player)
        memo_key = (remaining, belief)
        cached = self._memo.get(memo_key)
        if cached is not None:
            self.stats.memo_hits += 1
            return mass * cached
        self.stats.memo_misses += 1

        if remaining <= 0 or all(item.game.over for item in group):
            value = sum(
                (item.probability * _utility(item.game, root_player) for item in group),
                Fraction(),
            ) / mass
            self._memo[memo_key] = value
            return mass * value

        if len(group) != 1 and any(
            root_observation_key(item.game, root_player)
            != root_observation_key(group[0].game, root_player)
            for item in group[1:]
        ):
            value = sum(
                (self._solve(part, root_player, remaining)
                 for part in self._group(group, root_player)),
                Fraction(),
            ) / mass
            self._memo[memo_key] = value
            return mass * value

        first = group[0].game
        if first.over:
            value = sum(
                (item.probability * _utility(item.game, root_player) for item in group),
                Fraction(),
            ) / mass
            self._memo[memo_key] = value
            return mass * value

        if first.turn == root_player:
            legal_key = _search_key(first)
            if legal_key not in self._legal_cache:
                self._legal_cache[legal_key] = _legal_actions(first)
            best: Fraction | None = None
            for action in self._legal_cache[legal_key]:
                self.budget.visit()
                successors: list[WeightedState] = []
                for item in group:
                    for child, chance in _apply_with_chance(item.game, action):
                        successors.append(WeightedState(child, item.probability * chance))
                value = sum(
                    (self._solve(part, root_player, remaining - 1)
                     for part in self._group(tuple(successors), root_player)),
                    Fraction(),
                )
                if best is None or value > best:
                    best = value
            if best is None:
                raise AssertionError("empty root action set")
            conditional = best / mass
            self._memo[memo_key] = conditional
            return best

        successors = []
        for item in group:
            self.budget.visit()
            response = self._greedy_move(item.game)
            for child, chance in _apply_with_chance(item.game, response):
                successors.append(WeightedState(child, item.probability * chance))
        value = sum(
            (self._solve(part, root_player, remaining)
             for part in self._group(tuple(successors), root_player)),
            Fraction(),
        ) / mass
        self._memo[memo_key] = value
        return mass * value

    def value(self, states: tuple[WeightedState, ...], *, root_player: int,
              root_decisions: int = 2) -> Fraction:
        if not states:
            raise ValueError("at least one weighted state is required")
        if sum((item.probability for item in states), Fraction()) != 1:
            raise ValueError("root state probabilities must sum to one")
        if len(self._group(states, root_player)) != 1:
            raise ValueError("root worlds must share one public observation")
        return self._solve(states, root_player, root_decisions)

    def fixed_action_value(self, states: tuple[WeightedState, ...], *,
                           root_player: int, action: Move) -> Fraction:
        if not states:
            raise ValueError("at least one weighted state is required")
        if sum((item.probability for item in states), Fraction()) != 1:
            raise ValueError("root state probabilities must sum to one")
        if len(self._group(states, root_player)) != 1:
            raise ValueError("root worlds must share one public observation")
        if states[0].game.turn != root_player or states[0].game.over:
            raise ValueError("fixed action requires an active root turn")
        legal = _legal_actions(states[0].game)
        if action not in legal:
            raise ValueError("fixed action is illegal at the public root")
        successors = []
        for item in states:
            self.budget.visit()
            if action not in _legal_actions(item.game):
                raise ValueError("fixed action is not legal in every hidden world")
            for child, chance in _apply_with_chance(item.game, action):
                successors.append(WeightedState(child, item.probability * chance))
        return self._solve(tuple(successors), root_player, 1)

    def action_values_from_public_root(self, template, *, root_player: int):
        states = worlds_from_public_state(template, root_player=root_player)
        actions = _legal_actions(states[0].game)
        return tuple(
            (action, self.fixed_action_value(states, root_player=root_player, action=action))
            for action in actions
        )
