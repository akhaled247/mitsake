"""Match summaries. Outcomes are 1 / 0.5 / 0 for the named player."""

from __future__ import annotations

import math
from collections.abc import Callable

from .agents import make_agent
from .game import Game, play_match
from .lexicon import Lexicon


def empty_summary() -> dict:
    """Aggregate shape when every game was truncated before a rules end."""
    return {
        "games": 0,
        "wins": 0,
        "draws": 0,
        "losses": 0,
        "score_rate": None,
        "score_rate_se": None,
        "score_rate_ci95": None,
        "mean_spread": None,
        "spread_se": None,
        "spread_ci95": None,
    }


def summarize(outcomes: list[float], spreads: list[int]) -> dict:
    count = len(outcomes)
    if count == 0:
        raise ValueError("no games")
    mean_outcome = sum(outcomes) / count
    mean_spread = sum(spreads) / count
    outcome_se = _standard_error(outcomes, mean_outcome)
    spread_se = _standard_error([float(item) for item in spreads], mean_spread)
    wins = sum(1 for item in outcomes if item == 1.0)
    draws = sum(1 for item in outcomes if item == 0.5)
    losses = sum(1 for item in outcomes if item == 0.0)
    return {
        "games": count,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "score_rate": mean_outcome,
        "score_rate_se": outcome_se,
        "score_rate_ci95": _interval(mean_outcome, outcome_se),
        "mean_spread": mean_spread,
        "spread_se": spread_se,
        "spread_ci95": _interval(mean_spread, spread_se),
    }


def _interval(mean: float, se: float | None) -> list[float] | None:
    if se is None:
        return None
    return [mean - 1.96 * se, mean + 1.96 * se]


def _standard_error(values: list[float], mean: float) -> float | None:
    count = len(values)
    if count < 2:
        return None
    variance = sum((value - mean) ** 2 for value in values) / (count - 1)
    return math.sqrt(variance / count)


def play_series(
    lexicon: Lexicon,
    agent_a: str,
    agent_b: str,
    games: int,
    seed: int,
    *,
    endgame_mode: str = "wespa_double",
    candidates: int = 4,
    trials: int = 3,
    on_game: Callable[[int, Game, bool], None] | None = None,
) -> dict:
    """Alternate the starting player. Game i uses seed+i. Agent A starts on even i."""
    outcomes: list[float] = []
    spreads: list[int] = []
    truncated = 0
    for index in range(games):
        first_is_a = index % 2 == 0
        game = Game.new(lexicon, seed=seed + index, endgame_mode=endgame_mode)
        left = make_agent(agent_a if first_is_a else agent_b, seed=seed + index, candidates=candidates, trials=trials)
        right = make_agent(agent_b if first_is_a else agent_a, seed=seed + index + 10000, candidates=candidates, trials=trials)
        play_match(game, lambda player, left=left, right=right: left if player == 0 else right)
        if game.end_reason == "turn_limit":
            truncated += 1
            if on_game is not None:
                on_game(index, game, first_is_a)
            continue
        score_a = game.scores[0] if first_is_a else game.scores[1]
        score_b = game.scores[1] if first_is_a else game.scores[0]
        if score_a > score_b:
            outcomes.append(1.0)
        elif score_a == score_b:
            outcomes.append(0.5)
        else:
            outcomes.append(0.0)
        spreads.append(score_a - score_b)
        if on_game is not None:
            on_game(index, game, first_is_a)
    report = summarize(outcomes, spreads) if outcomes else empty_summary()
    report.update(
        {
            "agent_a": agent_a,
            "agent_b": agent_b,
            "seed": seed,
            "endgame_mode": endgame_mode,
            "lexicon": lexicon.name,
            "lexicon_size": len(lexicon),
            "starting_player": "alternate; A starts on even game index",
            "candidates": candidates,
            "trials": trials,
            "scheduled_games": games,
            "truncated_games": truncated,
        }
    )
    return report
