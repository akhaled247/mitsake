"""Opt-in whole-game clock allocation for the native depth-1 search.

The policy banks time saved on earlier decisions and makes a larger part of
that credit available when the two best public-view equity roots are close.
It is a wrapper so the default SearchAgent and champion clock stay unchanged.
"""

from __future__ import annotations

import math
import time

from .evaluate import equity
from .moves import generate_exchanges, pass_move
from .native_bridge import native_rank_search_candidates


class AmbiguityClockAllocator:
    def __init__(
        self,
        agent,
        *,
        initial_ms: float = 60_000.0,
        base_ms: float = 500.0,
        maximum_ms: float = 3_000.0,
        reserve_ms: float = 250.0,
        max_trials: int = 24,
        trial_rate_per_second: float | None = None,
        ambiguity_gap_ms: float = 12.0,
        early_bag_floor: int = 45,
    ) -> None:
        if initial_ms <= 0 or base_ms <= 0 or maximum_ms < base_ms:
            raise ValueError("invalid game-clock allocation limits")
        if reserve_ms < 0 or reserve_ms >= base_ms:
            raise ValueError("clock reserve must be nonnegative and below base budget")
        if max_trials < int(agent.trials) or ambiguity_gap_ms <= 0:
            raise ValueError("invalid trial or ambiguity limits")
        if trial_rate_per_second is not None and trial_rate_per_second <= 0:
            raise ValueError("trial rate must be positive")
        self.agent = agent
        self.initial_ms = float(initial_ms)
        self.remaining_ms = float(initial_ms)
        self.base_ms = float(base_ms)
        self.maximum_ms = float(maximum_ms)
        self.reserve_ms = float(reserve_ms)
        self.max_trials = int(max_trials)
        self.trial_rate_per_second = trial_rate_per_second
        self.ambiguity_gap_ms = float(ambiguity_gap_ms)
        self.early_bag_floor = int(early_bag_floor)
        self.credit_ms = 0.0
        self.spent_ms = 0.0
        self.overrun_ms = 0.0
        self.records: list[dict] = []

    def _ambiguity(self, view):
        if view.bag_count <= self.early_bag_floor:
            return 0.0, None, None
        roots = native_rank_search_candidates(view, candidates=2, candidate_pool="equity")
        if len(roots) < 2:
            return 0.0, None, roots[0] if roots else None
        values = [equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
                  for move in roots]
        gap = max(0.0, float(values[0] - values[1]))
        priority = min(1.0, max(0.0, 1.0 - gap / self.ambiguity_gap_ms))
        return priority, gap, roots[0]

    @staticmethod
    def _legal_fallback(view):
        exchanges = generate_exchanges(view.rack, view.bag_count)
        return exchanges[0] if exchanges else pass_move()

    def choose(self, view):
        full_started = time.perf_counter()
        clock_before = self.remaining_ms
        decision_started = full_started
        classification_error = None
        try:
            priority, gap, fallback = self._ambiguity(view)
        except Exception as exc:
            # The ambiguity probe is only an allocation hint. If it fails,
            # continue with the base search budget instead of losing the turn.
            priority, gap, fallback = 0.0, None, None
            classification_error = f"{type(exc).__name__}: {exc}"
        classify_ms = (time.perf_counter() - full_started) * 1000.0
        base_allowance = min(self.base_ms, max(0.0, self.remaining_ms - self.reserve_ms))
        cap_ms = min(
            self.maximum_ms,
            max(0.0, self.remaining_ms - self.reserve_ms),
            base_allowance + self.credit_ms * priority,
        )
        old_deadline = self.agent.total_decision_deadline_ms
        old_reserve = self.agent.search_decision_deadline_reserve_ms
        old_trials = self.agent.trials
        search_budget_ms = max(0.0, cap_ms - classify_ms)
        usable_ms = max(0.0, search_budget_ms - self.reserve_ms)
        if self.trial_rate_per_second is None:
            assigned_trials = old_trials * max(1, math.ceil(usable_ms / self.base_ms))
        else:
            assigned_trials = max(old_trials, math.ceil(usable_ms * self.trial_rate_per_second / 1000.0))
        self.agent.total_decision_deadline_ms = search_budget_ms
        self.agent.search_decision_deadline_reserve_ms = min(self.reserve_ms, search_budget_ms * 0.5)
        self.agent.trials = min(self.max_trials, assigned_trials)
        move = None
        error = None
        fallback_used = False
        try:
            if search_budget_ms > 0.0:
                move = self.agent.choose(view)
            if move is None:
                move = fallback if fallback is not None else self._legal_fallback(view)
                fallback_used = True
        except (TimeoutError, InterruptedError) as exc:
            error = f"{type(exc).__name__}: {exc}"
            move = fallback if fallback is not None else self._legal_fallback(view)
            fallback_used = True
        finally:
            elapsed_ms = (time.perf_counter() - decision_started) * 1000.0
            self.agent.total_decision_deadline_ms = old_deadline
            self.agent.search_decision_deadline_reserve_ms = old_reserve
            self.agent.trials = old_trials
            self.remaining_ms = max(0.0, self.remaining_ms - elapsed_ms)
            self.spent_ms += elapsed_ms
            overrun = max(0.0, elapsed_ms - cap_ms)
            self.overrun_ms += overrun
            self.credit_ms = max(0.0, self.credit_ms + base_allowance - elapsed_ms)
            self.records.append({
                "decision_index": len(self.records),
                "bag_count": int(view.bag_count),
                "ambiguity_gap": gap,
                "priority": priority,
                "classification_ms": classify_ms,
                "assigned_cap_ms": cap_ms,
                "search_budget_ms": search_budget_ms,
                "assigned_trials": min(self.max_trials, assigned_trials),
                "actual_wall_ms": elapsed_ms,
                "overrun_ms": overrun,
                "clock_before_ms": clock_before,
                "clock_after_ms": self.remaining_ms,
                "bank_credit_ms": self.credit_ms,
                "fallback_used": fallback_used,
                "classification_error": classification_error,
                "error": error,
            })
        return move
