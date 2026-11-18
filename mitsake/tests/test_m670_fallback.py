from __future__ import annotations

import pytest

from scrabble_engine.native_bridge import native_solve_exact_bounded_diagnostic


def test_bounded_diagnostic_rejects_unknown_fallback_policy_before_state_access() -> None:
    with pytest.raises(ValueError, match="fallback_policy"):
        native_solve_exact_bounded_diagnostic(None, time_budget_ms=0, fallback_policy=2)
