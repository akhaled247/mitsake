"""S4 ladder threshold gates (preregistered defaults from strength-phase-s4 spec)."""

from __future__ import annotations

import math
from typing import Any


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def paired_spread_ci95(spreads: list[float]) -> tuple[float, float]:
    """Normal-approx 95% CI for mean of paired spreads (game-level)."""
    n = len(spreads)
    if n < 2:
        m = _mean(spreads)
        return m, m
    mean = _mean(spreads)
    var = sum((x - mean) ** 2 for x in spreads) / (n - 1)
    se = math.sqrt(var / n)
    half = 1.96 * se
    return mean - half, mean + half


def score_rate(wins: int, draws: int, losses: int) -> float:
    total = wins + draws + losses
    if total == 0:
        return 0.0
    return (wins + 0.5 * draws) / total


def classify_prefix_panel(
    report: dict[str, Any],
    *,
    crushed_spread: float = -40.0,
    crushed_score_rate: float = 0.15,
    loss_spread: float = -8.0,
    win_spread: float = 8.0,
) -> str:
    """Return gate label: crushed | significant_loss | significant_win | ambiguous."""
    spreads: list[float] = []
    for g in report.get("games_detail", []):
        if "spread_search" in g:
            spreads.append(float(g["spread_search"]))
        elif "spread_a" in g:
            spreads.append(float(g["spread_a"]))
        else:
            raise KeyError("games_detail row missing spread_search or spread_a")
    if not spreads:
        raise ValueError("report missing games_detail spreads")
    mean = float(report.get("mean_spread", _mean(spreads)))
    ci_lo, ci_hi = paired_spread_ci95(spreads)
    wins = int(report.get("wins", 0))
    draws = int(report.get("draws", 0))
    losses = int(report.get("losses", 0))
    sr = score_rate(wins, draws, losses)

    if mean <= crushed_spread or sr <= crushed_score_rate:
        return "crushed"
    if mean <= loss_spread and ci_hi < 0:
        return "significant_loss"
    if mean >= win_spread and ci_lo > 0:
        return "significant_win"
    return "ambiguous"
