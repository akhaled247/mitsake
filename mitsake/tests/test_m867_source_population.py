import pytest

from scrabble_engine.m867_source_population import (
    SEED_START, SEED_STOP, common_descriptor_cells, coverage_gate,
    coverage_report, outputs_are_fresh, profile_for_seed, source_event,
    validate_complete_frame,
)


def _complete_rows():
    rows = []
    for seed in range(SEED_START, SEED_STOP + 1):
        profile = profile_for_seed(seed)
        descriptor = [0, 0, profile % 3, seed & 1]
        # add parity-shared cells to both arms, with treatment diversity cells
        if seed < SEED_START + 96:
            descriptor = [0, 0, ((seed - SEED_START) // 2) % 3, 0]
        rows.append({"seed": seed, "arm": "control", "profile": None,
                     "game_complete": True, "eligible": True, "descriptor": descriptor})
        rows.append({"seed": seed, "arm": "treatment", "profile": profile,
                     "game_complete": True, "eligible": True, "descriptor": descriptor})
    return rows


def test_profile_assignment_is_balanced_across_seats_and_parity():
    counts = {i: [0, 0] for i in range(4)}
    for seed in range(SEED_START, SEED_STOP + 1):
        counts[profile_for_seed(seed)][seed & 1] += 1
    assert counts == {i: [16, 16] for i in range(4)}
    with pytest.raises(ValueError):
        profile_for_seed(SEED_START - 1)


def test_complete_pair_frame_and_gate_are_deterministic():
    rows = _complete_rows()
    assert validate_complete_frame(rows) == {i: 32 for i in range(4)}
    assert common_descriptor_cells(rows)["control"]
    assert coverage_gate(rows)["pass"] is False
    report = coverage_report(rows)
    assert report["paired_seed_eligibility"]["both_eligible"] == 128
    assert report["treatment_profile_game_counts"] == {i: 32 for i in range(4)}


def test_frame_rejects_duplicate_or_missing_seed_arm():
    rows = _complete_rows()
    with pytest.raises(ValueError):
        validate_complete_frame(rows[:-1])
    with pytest.raises(ValueError):
        validate_complete_frame(rows + [rows[0]])


def test_frame_rejects_profile_leak_or_incomplete_game():
    rows = _complete_rows()
    rows[1]["profile"] = (rows[1]["profile"] + 1) % 4
    with pytest.raises(ValueError):
        validate_complete_frame(rows)


def test_frame_rejects_malformed_descriptor():
    rows = _complete_rows()
    rows[0]["descriptor"] = [3, 0, 0, 0]
    with pytest.raises(ValueError):
        validate_complete_frame(rows)


def test_event_schema_excludes_hidden_or_root_state_and_no_resume(tmp_path):
    row = source_event(seed=SEED_START, arm="control", profile=None,
                       eligible=False, descriptor=None, turn_index=48,
                       game_complete=True)
    assert set(row) == {"seed", "arm", "profile", "game_complete", "eligible",
                        "descriptor", "turn_index"}
    events, result = tmp_path / "events", tmp_path / "result"
    assert outputs_are_fresh(events, result)
    events.touch()
    assert not outputs_are_fresh(events, result)
    rows = _complete_rows()
    rows[0]["game_complete"] = False
    with pytest.raises(ValueError):
        validate_complete_frame(rows)
