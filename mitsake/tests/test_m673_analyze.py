from __future__ import annotations

from copy import deepcopy

import pytest

from scrabble_engine.robust_reply_diagnostic import M673_REPLY_MODELS
from scripts.m673_analyze import _bootstrap, _verify_and_score


def _valid_row() -> dict:
    actions = [f"a{index}" for index in range(12)]
    baseline = {action: float(12 - index) for index, action in enumerate(actions)}
    treatment = {
        model: {action: float(12 - index) for index, action in enumerate(actions)}
        for model in M673_REPLY_MODELS
    }
    treatment["score_top3_uniform"] = {action: float(index) for index, action in enumerate(actions)}
    treatment["equity_softmax_all"] = {
        action: float(6 - abs(index - 5)) for index, action in enumerate(actions)
    }
    reference = deepcopy(treatment)
    from scrabble_engine.robust_reply_policy import minimax_regret_action
    selected = minimax_regret_action(
        treatment, reference_model="max_score", tie_order=actions
    ).action
    baseline_action = actions[0]
    regrets = {
        model: {
            "baseline": max(values.values()) - values[baseline_action],
            "treatment": max(values.values()) - values[selected],
        }
        for model, values in reference.items()
    }
    baseline_loss = max(values["baseline"] for values in regrets.values())
    treatment_loss = max(values["treatment"] for values in regrets.values())
    return {
        "position_id": "synthetic",
        "source_game_id": "synthetic-game",
        "profile": "macondo-hasty",
        "root_action_ids": actions,
        "baseline_action": baseline_action,
        "treatment_action": selected,
        "baseline_selection_means": baseline,
        "treatment_selection_means": treatment,
        "reference_means": reference,
        "baseline_worst_case_regret": baseline_loss,
        "treatment_worst_case_regret": treatment_loss,
        "paired_loss_delta": treatment_loss - baseline_loss,
        "calls": {"baseline": 1152, "treatment": 1152, "reference": 9216},
        "expected_calls": {"baseline": 1152, "treatment": 1152, "reference": 9216},
    }


def test_analyzer_recomputes_selectors_and_reference_regret():
    result = _verify_and_score(_valid_row())
    assert result["source_game_id"] == "synthetic-game"
    assert result["paired_loss_delta"] <= 0


def test_analyzer_fails_closed_on_tampered_primary_delta():
    row = _valid_row()
    row["paired_loss_delta"] += 1.0
    with pytest.raises(ValueError, match="paired loss does not reproduce"):
        _verify_and_score(row)


def test_stratified_bootstrap_is_reproducible_and_balanced():
    rows = [
        {"profile": profile, "paired_loss_delta": float(index)}
        for profile in ("macondo-hasty", "macondo-simming", "macondo-elite")
        for index in range(5)
    ]
    first = _bootstrap(rows, "a" * 64, "heldout", replicates=1000)
    second = _bootstrap(rows, "a" * 64, "heldout", replicates=1000)
    assert first == second
    assert first["ci95"][0] <= 2.0 <= first["ci95"][1]
