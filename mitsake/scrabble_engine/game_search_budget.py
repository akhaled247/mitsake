"""Opt-in game-level search-wall credit ledger for research prototypes."""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class SearchBudgetTicket:
    """Allowance issued for one decision; finish it exactly once."""

    available_ms: float
    cap_ms: float


class GameSearchBudget:
    """Carry unused per-turn search allowance forward, including overrun debt.

    Instantiate one ledger per player per game. Call ``begin_decision`` before
    the measured search interval and ``finish_decision`` with its elapsed wall
    time. The ledger intentionally does not choose a search procedure.
    """

    def __init__(self, per_turn_credit_ms: float, max_turn_cap_ms: float) -> None:
        values = (per_turn_credit_ms, max_turn_cap_ms)
        if any(not math.isfinite(value) or value <= 0.0 for value in values):
            raise ValueError(values)
        self.per_turn_credit_ms = float(per_turn_credit_ms)
        self.max_turn_cap_ms = float(max_turn_cap_ms)
        self.balance_ms = 0.0
        self.decisions = 0
        self.charged_ms = 0.0
        self._open_ticket: SearchBudgetTicket | None = None

    def begin_decision(self) -> SearchBudgetTicket:
        if self._open_ticket is not None:
            raise RuntimeError("previous decision has not been charged")
        available = self.balance_ms + self.per_turn_credit_ms
        ticket = SearchBudgetTicket(
            available_ms=available,
            cap_ms=min(self.max_turn_cap_ms, max(0.0, available)),
        )
        self._open_ticket = ticket
        return ticket

    def finish_decision(self, actual_elapsed_ms: float) -> float:
        if self._open_ticket is None:
            raise RuntimeError("begin_decision must precede finish_decision")
        if not math.isfinite(actual_elapsed_ms) or actual_elapsed_ms < 0.0:
            raise ValueError(actual_elapsed_ms)
        self.balance_ms = self._open_ticket.available_ms - float(actual_elapsed_ms)
        self.charged_ms += float(actual_elapsed_ms)
        self.decisions += 1
        self._open_ticket = None
        return self.balance_ms

    def assert_conserved(self, *, abs_tol_ms: float = 1e-7) -> None:
        if self._open_ticket is not None:
            raise RuntimeError("cannot check conservation with an open decision")
        credited = self.decisions * self.per_turn_credit_ms
        if not math.isclose(
            self.charged_ms + self.balance_ms,
            credited,
            rel_tol=0.0,
            abs_tol=abs_tol_ms,
        ):
            raise AssertionError(
                f"budget conservation failed: charged={self.charged_ms}, "
                f"balance={self.balance_ms}, credited={credited}"
            )
