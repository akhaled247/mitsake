"""Focused POST_HOC_DEVELOPMENT tests for M-957 8x12 budget reshape helpers."""

from pathlib import Path

from scripts import m957_budget_reshape as m


def test_search_seed_is_disclosed_m957_offset_and_shared():
    assert m.search_seed_for(20298795) == 20298795 + 957000
    assert m.search_seed_for(20298814) == m.search_seed_for(20298814)


def test_nominal_work_is_support_times_trials_not_configured_product():
    assert m.nominal_work(17, 8) == 136
    assert m.nominal_work(12, 12) == 144
    assert not m.equal_work_proven([136] * 20, [144] * 20, [136] * 20, [144] * 20)


def test_world_draw_is_without_replacement_from_unseen_pool():
    pool = ["A", "A", "B", "C", "?"]
    assert m.world_without_replacement_ok(["A", "B", "?"], pool)
    assert not m.world_without_replacement_ok(["A", "A", "A"], pool)


def test_crossfit_halves_are_deterministic_24_24():
    per = [[1.0] * 24 + [0.0] * 24, [0.0] * 24 + [2.0] * 24]
    cf = m.crossfit_choose_score(per, [0, 1])
    assert cf["choose_first24_index"] == 0
    assert cf["choose_second24_index"] == 1
    assert cf["score_second24_utility"] == 0.0
    assert cf["score_first24_utility"] == 0.0


def test_verdict_never_claims_equal_work_or_adoption_on_fail_case():
    summary = {
        "equal_work_proven": False,
        "support_count_delta_candidate_minus_production": {"mean": -3.0},
        "union_best_in_production_support": {"mean": 1.0},
        "union_best_in_candidate_support": {"mean": 0.7},
        "nominal_work_ratio_candidate_over_production": {
            "geometric_mean": 1.15,
            "lower_95": 1.02,
            "upper_95": 1.3,
        },
        "full_trials_ratio_candidate_over_production": {
            "geometric_mean": 1.1,
            "lower_95": 1.0,
            "upper_95": 1.2,
        },
        "candidate_cap_hits": 0,
        "production_cap_hits": 0,
        "candidate_fallback_positions": 0,
        "selected_48_mean_delta_candidate_minus_production": {
            "mean": -1.0,
            "lower_95": -2.0,
            "upper_95": -0.1,
        },
        "support_crossfit_utility_delta_candidate_minus_production": {
            "mean": 0.0,
            "lower_95": -1.0,
            "upper_95": 1.0,
        },
    }
    verdict = m.verdict_from_summary(summary)
    assert verdict["candidate_8x12_plausible_for_fresh_prospective_comparison"] is False
    assert verdict["equal_work"] is False
    assert "POST_HOC_DEVELOPMENT" in verdict["note"]


def test_self_test_and_native_smoke():
    m.self_test()


def test_union_best_proportion_uses_bounded_wilson():
    w19 = m.proportion_ci(19, 20)
    assert w19["mean"] == 0.95
    assert w19["interval"] == "two-sided_95_wilson"
    assert 0.0 <= w19["lower_95"] < 0.95 < w19["upper_95"] <= 1.0
    w20 = m.proportion_ci(20, 20)
    assert w20["mean"] == 1.0
    assert w20["upper_95"] <= 1.0


def test_protected_m957_outputs_are_separate_paths():
    assert m.OUT_JSON.name == "budget_reshape.json"
    assert m.OUT_MD.name == "budget_reshape.md"
    assert "raw_diagnostic.json" in m.PROTECTED_M957
    assert m.OUT_JSON.name not in m.PROTECTED_M957
    assert Path(m.EXP).name == "M-957"
