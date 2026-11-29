"""Small-game OOS/MCCFR prototype for the isolated M860 experiment.

This module is not imported by Scrabble agents and is not a game engine.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import random
from typing import Iterable

OUTSIDE = "outside"
INSIDE = "inside"
L = 0
R = 1
DELTA = 0.5
EXPLORATION = 0.4
RM_SMOOTH = 0.01
CHANCE_OUTSIDE = 2.0 / 3.0


@dataclass(frozen=True)
class Terminal:
    chance: str
    p0_action: int
    p1_action: int | None
    utility0: float

    @property
    def history_prefixes(self) -> tuple[str, ...]:
        p0_history = f"p0:{self.chance}"
        if self.chance == OUTSIDE:
            return (p0_history,)
        return (p0_history, f"p1:inside:{self.p0_action}")


def terminal_rows(sigma0: tuple[float, float], sigma1: tuple[float, float],
                  update_player: int, known: frozenset[int],
                  epsilon: float = EXPLORATION) -> tuple[tuple[Terminal, float, float], ...]:
    """Return (terminal, full-root sample probability, target sample probability).

    Target sampling is conditional on reaching Player 1's inside information set.
    Unknown information sets use the frozen uniform default playout.
    """
    sample0 = _behavior(sigma0, update_player == 0, epsilon)
    sample1 = _behavior(sigma1 if 1 in known else (0.5, 0.5), update_player == 1, epsilon)
    rows: list[tuple[Terminal, float, float]] = []
    for chance, chance_p in ((OUTSIDE, CHANCE_OUTSIDE), (INSIDE, 1.0 - CHANCE_OUTSIDE)):
        for a0, p0 in enumerate(sample0):
            if chance == OUTSIDE:
                rows.append((Terminal(chance, a0, None, 1.0 if a0 == L else 0.0), chance_p * p0, 0.0))
            else:
                for a1, p1 in enumerate(sample1):
                    payoff = 3.0 if a0 == a1 else 0.0
                    rows.append((Terminal(chance, a0, a1, payoff),
                                 chance_p * p0 * p1, 0.0))
    target_mass = sum(full for t, full, _ in rows if t.chance == INSIDE)
    return tuple((t, full, full / target_mass if t.chance == INSIDE else 0.0)
                 for t, full, _ in rows)


def mixture_probabilities(rows: Iterable[tuple[Terminal, float, float]],
                           delta: float) -> tuple[tuple[Terminal, float], ...]:
    return tuple((terminal, (1.0 - delta) * full + delta * target)
                 for terminal, full, target in rows)


def _behavior(sigma: tuple[float, float], is_updater: bool, epsilon: float):
    if not is_updater:
        return sigma
    return tuple(epsilon * 0.5 + (1.0 - epsilon) * p for p in sigma)


def _normalize(values: list[float]) -> tuple[float, float]:
    total = sum(values)
    if total <= 0.0:
        return (0.5, 0.5)
    return (values[0] / total, values[1] / total)


def _policy(regrets: list[float]) -> tuple[float, float]:
    positive = [max(0.0, r) for r in regrets]
    raw = _normalize(positive)
    return tuple(RM_SMOOTH * 0.5 + (1.0 - RM_SMOOTH) * p for p in raw)


@dataclass
class OOS:
    delta: float = DELTA
    epsilon: float = EXPLORATION
    rng_seed: int = 8600001
    regrets: dict[int, list[float]] = field(default_factory=lambda: {0: [0.0, 0.0], 1: [0.0, 0.0]})
    strategy_sum: dict[int, list[float]] = field(default_factory=lambda: {0: [0.0, 0.0], 1: [0.0, 0.0]})
    known: set[int] = field(default_factory=lambda: {0})
    trajectories: int = 0
    targeted_trajectories: int = 0
    max_importance_weight: float = 0.0
    rng: random.Random = field(init=False, repr=False)

    def __post_init__(self):
        if not 0.0 <= self.delta < 1.0:
            raise ValueError("target probability delta must be in [0, 1)")
        if not 0.0 < self.epsilon <= 1.0:
            raise ValueError("sampling exploration epsilon must be in (0, 1]")
        self.rng = random.Random(self.rng_seed)

    def current_policy(self) -> dict[int, tuple[float, float]]:
        return {0: _policy(self.regrets[0]),
                1: _policy(self.regrets[1]) if 1 in self.known else (0.5, 0.5)}

    def step(self) -> None:
        updater = self.trajectories % 2
        sigma = self.current_policy()
        rows = terminal_rows(sigma[0], sigma[1], updater, frozenset(self.known), self.epsilon)
        q_rows = mixture_probabilities(rows, self.delta)
        use_target = self.rng.random() < self.delta
        if use_target:
            self.targeted_trajectories += 1
            eligible = [(t, p) for t, _, p in rows if p > 0.0]
        else:
            eligible = [(t, p) for t, p, _ in rows if p > 0.0]
        terminal = _sample(self.rng, eligible)
        q_terminal = next(q for t, q in q_rows if t == terminal)
        if q_terminal <= 0.0:
            raise AssertionError("sampled terminal has zero registered mixture probability")

        # Regret updates use the outcome-sampling counterfactual estimator.
        for player, action in ((0, terminal.p0_action), (1, terminal.p1_action)):
            if action is None:
                continue
            if player not in self.known:
                self.known.add(player)
                continue
            if player == updater:
                counterfactual_reach, continuation = _counterfactual_terms(
                    terminal, player, sigma
                )
                utility = terminal.utility0 if player == 0 else -terminal.utility0
                estimate = counterfactual_reach * continuation * utility / q_terminal
                self.max_importance_weight = max(
                    self.max_importance_weight,
                    counterfactual_reach * continuation / q_terminal,
                )
                sampled_sigma = sigma[player][action]
                for candidate in (L, R):
                    regret_delta = ((1.0 if candidate == action else 0.0) - sampled_sigma) * estimate
                    self.regrets[player][candidate] += regret_delta
            else:
                prefix = terminal.history_prefixes[0] if player == 0 else terminal.history_prefixes[-1]
                q_prefix = sum(q for t, q in q_rows if prefix in t.history_prefixes)
                if q_prefix <= 0.0:
                    raise AssertionError("sampled information-state history has zero reach probability")
                own_reach = 1.0  # neither player has an earlier decision in this witness
                weight = own_reach / q_prefix
                for candidate in (L, R):
                    self.strategy_sum[player][candidate] += weight * sigma[player][candidate]

        self.trajectories += 1

    def run(self, trajectories: int) -> None:
        if trajectories < self.trajectories:
            raise ValueError("trajectory budget cannot move backward")
        while self.trajectories < trajectories:
            self.step()

    def average_policy(self) -> dict[int, tuple[float, float]]:
        return {player: _normalize(values) for player, values in self.strategy_sum.items()}


def _counterfactual_terms(terminal: Terminal, player: int,
                          sigma: dict[int, tuple[float, float]]) -> tuple[float, float]:
    """Return opponent/chance reach to the sampled history and strategy suffix."""
    if player == 0:
        prefix = CHANCE_OUTSIDE if terminal.chance == OUTSIDE else 1.0 - CHANCE_OUTSIDE
        continuation = 1.0 if terminal.chance == OUTSIDE else sigma[1][terminal.p1_action]
        return prefix, continuation
    if terminal.chance != INSIDE:
        raise AssertionError("Player 1 has no decision on the outside branch")
    return ((1.0 - CHANCE_OUTSIDE) * sigma[0][terminal.p0_action], 1.0)


def _sample(rng: random.Random, rows: list[tuple[Terminal, float]]) -> Terminal:
    draw = rng.random()
    cumulative = 0.0
    for terminal, probability in rows:
        cumulative += probability
        if draw < cumulative:
            return terminal
    if rows and abs(cumulative - 1.0) <= 1e-12:
        return rows[-1][0]
    raise ValueError(f"sampling distribution sums to {cumulative}, not one")
