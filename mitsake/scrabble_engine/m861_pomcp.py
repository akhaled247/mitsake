"""Finite POMCP/history-tree witness for M861; isolated from Scrabble agents."""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import random
from typing import Mapping

SAFE = "SAFE"
SAMPLE = "SAMPLE"
GUESS_ACTIONS = (0, 1, 2)
SAFE_VALUE = 0.72
SAMPLE_COST = 0.10


def channel(scenario: str) -> dict[int, dict[str, float]]:
    if scenario == "noisy":
        observations = ("A", "B", "C")
        return {state: {obs: 0.8 if observations[state] == obs else 0.1
                        for obs in observations} for state in range(3)}
    if scenario == "perfect":
        return {state: {str(state): 1.0} for state in range(3)}
    if scenario == "null":
        return {state: {obs: 1.0 / 3.0 for obs in ("A", "B", "C")}
                for state in range(3)}
    raise ValueError(f"unknown observation scenario: {scenario}")


def _sample_weighted(rng: random.Random, probabilities: Mapping[str, float]) -> str:
    draw = rng.random()
    cumulative = 0.0
    for observation, probability in probabilities.items():
        cumulative += probability
        if draw < cumulative:
            return observation
    if abs(cumulative - 1.0) <= 1e-12:
        return next(reversed(probabilities))
    raise ValueError("observation channel does not sum to one")


@dataclass
class Arm:
    visits: int = 0
    value_sum: float = 0.0

    @property
    def mean(self) -> float:
        return self.value_sum / self.visits if self.visits else 0.0


def _select(arms: Mapping[object, Arm], rng: random.Random,
            exploration: float = math.sqrt(2.0)):
    for action, arm in arms.items():
        if arm.visits == 0:
            return action
    total = sum(arm.visits for arm in arms.values())
    return max(arms, key=lambda action: (
        arms[action].mean + exploration * math.sqrt(math.log(total) / arms[action].visits),
        -list(arms).index(action),
    ))


@dataclass
class HistoryTreePlanner:
    rng_seed: int
    leaks_hidden_state: bool = False
    root: dict[str, Arm] = field(default_factory=lambda: {SAFE: Arm(), SAMPLE: Arm()})
    child: dict[object, dict[int, Arm]] = field(default_factory=dict)
    rng: random.Random = field(init=False, repr=False)
    trajectories: int = 0
    hidden_state_keys: set[int] = field(default_factory=set)

    def __post_init__(self):
        self.rng = random.Random(self.rng_seed)

    def _child_key(self, observation: str, hidden_state: int) -> object:
        if self.leaks_hidden_state:
            self.hidden_state_keys.add(hidden_state)
            return observation, hidden_state
        return observation

    def step(self, observation_channel: Mapping[int, Mapping[str, float]]) -> None:
        hidden = self.rng.randrange(3)
        action = _select(self.root, self.rng)
        if action == SAFE:
            reward = SAFE_VALUE
        else:
            observation = _sample_weighted(self.rng, observation_channel[hidden])
            key = self._child_key(observation, hidden)
            guesses = self.child.setdefault(key, {guess: Arm() for guess in GUESS_ACTIONS})
            guess = _select(guesses, self.rng)
            reward = (1.0 if guess == hidden else 0.0) - SAMPLE_COST
            guesses[guess].visits += 1
            guesses[guess].value_sum += reward
        self.root[action].visits += 1
        self.root[action].value_sum += reward
        self.trajectories += 1

    def run(self, observation_channel: Mapping[int, Mapping[str, float]],
            trajectories: int) -> None:
        if trajectories < self.trajectories:
            raise ValueError("trajectory budget cannot move backward")
        while self.trajectories < trajectories:
            self.step(observation_channel)

    def selected_action(self) -> str:
        return max(self.root, key=lambda action: (
            self.root[action].mean, -list(self.root).index(action)
        ))

    def history_keys(self) -> tuple[object, ...]:
        return tuple(self.child)
