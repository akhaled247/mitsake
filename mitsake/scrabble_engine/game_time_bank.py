"""Per-game wall-time budget accounting for experimental search policies."""

from __future__ import annotations

import math


class GameTimeBank:
    def __init__(
        self,
        initial_ms: float,
        base_decision_ms: float,
        max_decision_ms: float,
        *,
        transfer_enabled: bool = True,
    ) -> None:
        initial_ms = float(initial_ms)
        base_decision_ms = float(base_decision_ms)
        max_decision_ms = float(max_decision_ms)
        if not math.isfinite(initial_ms) or initial_ms < 0:
            raise ValueError("initial game time must be finite and nonnegative")
        if not math.isfinite(base_decision_ms) or base_decision_ms <= 0:
            raise ValueError("base decision time must be finite and positive")
        if not math.isfinite(max_decision_ms) or max_decision_ms < base_decision_ms:
            raise ValueError("maximum decision time must be finite and at least the base")
        self.initial_ms = initial_ms
        self.base_decision_ms = base_decision_ms
        self.max_decision_ms = max_decision_ms
        self.transfer_enabled = bool(transfer_enabled)
        self.remaining_ms = initial_ms
        self.transfer_credit_ms = 0.0
        self.spent_ms = 0.0
        self.overrun_ms = 0.0
        self.assigned_caps_ms: list[float] = []
        self.assigned_trial_budgets: list[int] = []
        self.decision_overruns_ms: list[float] = []
        self._base_allowance_for_last_decision = 0.0
        self._decision_open = False

    def next_cap_ms(self) -> float:
        if self._decision_open:
            raise RuntimeError("previous game-time decision has not been debited")
        self._base_allowance_for_last_decision = min(self.base_decision_ms, self.remaining_ms)
        transferable = self.transfer_credit_ms if self.transfer_enabled else 0.0
        cap = min(
            self.max_decision_ms,
            self._base_allowance_for_last_decision + transferable,
            self.remaining_ms,
        )
        self.assigned_caps_ms.append(cap)
        self._decision_open = True
        return cap

    def trial_budget_for_cap(self, cap_ms: float) -> int:
        cap_ms = float(cap_ms)
        if not math.isfinite(cap_ms) or cap_ms < 0 or cap_ms > self.max_decision_ms:
            raise ValueError("decision cap must be finite and within the game-time policy")
        rounds = max(1, math.ceil(16 * cap_ms / self.base_decision_ms))
        trials = min(128, 4 * rounds)
        if self._decision_open:
            self.assigned_trial_budgets.append(trials)
        return trials

    def debit(self, elapsed_ms: float) -> float:
        elapsed_ms = float(elapsed_ms)
        if not math.isfinite(elapsed_ms) or elapsed_ms < 0:
            raise ValueError("elapsed decision time must be finite and nonnegative")
        if not self._decision_open:
            raise RuntimeError("game-time decision must be assigned before debit")
        allowance_before = self.remaining_ms
        self.remaining_ms -= elapsed_ms
        self.spent_ms += elapsed_ms
        self.overrun_ms += max(0.0, elapsed_ms - allowance_before)
        self.decision_overruns_ms.append(
            max(0.0, elapsed_ms - self.assigned_caps_ms[-1])
            if self.assigned_caps_ms
            else 0.0
        )
        # Avoid negative residue from floating-point subtraction.
        self.remaining_ms = max(0.0, self.remaining_ms)
        self._decision_open = False
        if self.remaining_ms == 0.0 or not self.transfer_enabled:
            self.transfer_credit_ms = 0.0
        else:
            self.transfer_credit_ms = max(
                0.0,
                self.transfer_credit_ms + self._base_allowance_for_last_decision - elapsed_ms,
            )
        return self.remaining_ms
