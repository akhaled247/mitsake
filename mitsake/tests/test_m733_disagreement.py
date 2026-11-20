import pytest
import subprocess
import sys

from scripts.m733_disagreement import (
    candidate0_holdout_regret,
    derive_world_seed,
    pilot_disagreement,
    select_cohorts,
)
from scripts.m733_collect import _analyze, _run_child


def test_pilot_disagreement_uses_common_world_means_and_low_index_ties():
    matrix = [[float(world) for world in range(8)] for _ in range(12)]
    matrix[4] = [value + 2.0 for value in matrix[4]]
    result = pilot_disagreement(matrix)
    assert result["pilot_choice"] == 4
    assert result["disagreement_gap"] == pytest.approx(2.0)
    assert pilot_disagreement([[0.0] * 8 for _ in range(12)])["pilot_choice"] == 0


@pytest.mark.parametrize("bad", [
    [[0.0] * 7 for _ in range(12)],
    [[0.0] * 8 for _ in range(11)],
])
def test_pilot_rejects_wrong_matrix_shape(bad):
    with pytest.raises(ValueError):
        pilot_disagreement(bad)


def test_cohort_selection_is_deterministic_disjoint_and_ranked():
    rows = [
        {"seed": 100 + index, "game_index": 0, "turn_index": 4,
         "disagreement_gap": float(index)}
        for index in range(60)
    ]
    first = select_cohorts(rows)
    second = select_cohorts(rows)
    assert [row["seed"] for row in first["mined"]] == list(range(159, 139, -1))
    assert first == second
    assert len({row["seed"] for row in first["mined"] + first["random"]}) == 40


def test_cohort_selection_rejects_duplicate_games_or_short_pool():
    rows = [{"seed": 1, "game_index": 0, "disagreement_gap": 0.0}]
    with pytest.raises(ValueError, match="insufficient"):
        select_cohorts(rows)
    duplicated = [dict(seed=1, game_index=0, disagreement_gap=0.0) for _ in range(40)]
    with pytest.raises(ValueError, match="unique root"):
        select_cohorts(duplicated)


def test_candidate_zero_holdout_regret_uses_256_world_means():
    matrix = [[0.0] * 256 for _ in range(12)]
    matrix[3] = [5.0] * 256
    result = candidate0_holdout_regret(matrix)
    assert result["holdout_oracle"] == 3
    assert result["candidate0_regret"] == pytest.approx(5.0)
    assert candidate0_holdout_regret([[1.0] * 256 for _ in range(12)])["holdout_oracle"] == 0


def test_pilot_and_holdout_world_seed_streams_are_disjoint_and_reproducible():
    pilot = {derive_world_seed(10, i, "pilot") for i in range(8)}
    holdout = {derive_world_seed(10, i, "holdout") for i in range(256)}
    assert len(pilot) == 8
    assert len(holdout) == 256
    assert pilot.isdisjoint(holdout)
    assert derive_world_seed(10, 3, "pilot") == derive_world_seed(10, 3, "pilot")


def test_frozen_analysis_compares_disjoint_cohorts_and_bootstraps_roots():
    pilots = [
        {"seed": 1000 + index, "game_index": 0, "turn_index": 3,
         "disagreement_gap": float(index), "pilot_choice": 0}
        for index in range(60)
    ]
    selected = select_cohorts(pilots)
    mined = {(row["seed"], 0) for row in selected["mined"]}
    holdouts = [
        {"seed": row["seed"], "game_index": 0,
         "candidate0_regret": 1.0 if (row["seed"], 0) in mined else 0.0}
        for row in selected["mined"] + selected["random"]
    ]
    result = _analyze(pilots, holdouts)
    assert result["mined_roots"] == result["random_roots"] == 20
    assert result["mined_minus_random_regret"] == pytest.approx(1.0)
    assert result["root_bootstrap_95"] == pytest.approx([1.0, 1.0])
    assert result["advancement"] is True
    assert result["evidence_against"] is False


def test_parent_runner_enforces_hard_child_timeout():
    with pytest.raises(subprocess.TimeoutExpired):
        _run_child([sys.executable, "-c", "import time; time.sleep(5)"], 0.1)
