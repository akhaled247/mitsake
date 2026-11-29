"""Isolated M857 finite-outcome score-conditioned tail utility prototype."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence


def tail_cvar(outcomes: Sequence[float], tau: float, *, tail: str) -> float:
    """Return the equally weighted mean of the worst/best ``tau`` mass.

    Fractional mass at the quantile boundary is included exactly. ``tail`` is
    ``"lower"`` for the worst outcomes and ``"upper"`` for the best outcomes.
    """
    if not outcomes:
        raise ValueError("outcomes must be nonempty")
    if not math.isfinite(tau) or not 0.0 < tau <= 1.0:
        raise ValueError("tau must be finite and in (0, 1]")
    if tail not in ("lower", "upper"):
        raise ValueError("tail must be 'lower' or 'upper'")

    values = [float(value) for value in outcomes]
    if not all(math.isfinite(value) for value in values):
        raise ValueError("outcomes must all be finite")

    ordered = sorted(values, reverse=(tail == "upper"))
    mass = tau * len(ordered)
    whole = int(mass)
    fraction = mass - whole
    total = sum(ordered[:whole])
    if fraction > 0.0:
        total += fraction * ordered[whole]
    return total / mass


def select_action(
    action_outcomes: Mapping[str, Sequence[float]],
    score_margin: float,
    *,
    tau: float = 0.25,
) -> tuple[str, float]:
    """Choose by lower-tail CVaR when tied/ahead, upper-tail when behind.

    Ties in CVaR are resolved by higher expected spread. Remaining ties retain
    mapping insertion order, making the result deterministic.
    """
    if not action_outcomes:
        raise ValueError("action_outcomes must be nonempty")
    if not math.isfinite(score_margin):
        raise ValueError("score_margin must be finite")
    tail = "lower" if score_margin >= 0.0 else "upper"

    best_action: str | None = None
    best_utility = -math.inf
    best_mean = -math.inf
    for action, outcomes in action_outcomes.items():
        if not isinstance(action, str) or not action:
            raise ValueError("action names must be nonempty strings")
        utility = tail_cvar(outcomes, tau, tail=tail)
        mean = sum(float(value) for value in outcomes) / len(outcomes)
        if utility > best_utility or (utility == best_utility and mean > best_mean):
            best_action = action
            best_utility = utility
            best_mean = mean

    assert best_action is not None
    return best_action, best_utility
