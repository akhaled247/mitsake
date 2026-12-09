import json
from pathlib import Path

import pytest

from scripts import m959_symmetric_root_support_screen as m959


def _state(*, view="empty", rack="AEINRST", move=None, root_ids=None, visits=None):
    return {
        "public_view": {"board": view},
        "rack": rack,
        "move": move,
        "root_ids": [] if root_ids is None else root_ids,
        "root_visits": [] if visits is None else visits,
    }


def _isolate_exp(monkeypatch, tmp_path: Path) -> Path:
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    monkeypatch.setattr(m959, "EXP", experiments)
    monkeypatch.setattr(m959, "RESERVATION", tmp_path / "M-959_seed_reservation.json")
    monkeypatch.setattr(m959, "FREEZE", tmp_path / "source_freeze.json")
    monkeypatch.setattr(m959, "PREFLIGHT", tmp_path / "preflight.json")
    monkeypatch.setattr(m959, "OUT", tmp_path / "M-959")
    monkeypatch.setattr(m959, "MASTER_SEED", tmp_path / "M-959_master_seed.txt")
    return experiments


def test_registered_seed_block_is_fresh_forty():
    assert m959.SEEDS == list(range(20299135, 20299175))
    assert len(m959.SEEDS) == 40
    assert m959.retired_reuse_collision(m959.SEEDS) is None
    assert m959.retired_reuse_collision([20298231])
    assert m959.retired_reuse_collision([20298271])
    assert m959.retired_reuse_collision([20298715])
    assert m959.retired_reuse_collision([20298935])
    assert m959.retired_reuse_collision([20299095])
    assert m959.retired_reuse_collision([20299134])
    assert m959.retired_reuse_collision(list(range(20299095, 20299135)))


def test_arm_order_alternates():
    assert m959.arm_order(0) == (m959.CONTROL, m959.TREATMENT)
    assert m959.arm_order(1) == (m959.TREATMENT, m959.CONTROL)


def test_opening_matches_positive_root_equal_count_eight_visits_unique_treatment_orbits():
    control = _state(
        move={"kind": "play"},
        root_ids=["[(0, 7, 'A', False)]", "[(0, 8, 'E', False)]"],
        visits=[8, 8],
    )
    treatment = _state(
        move={"kind": "play"},
        root_ids=["[(7, 0, 'A', False)]", "[(8, 0, 'E', False)]"],
        visits=[8, 8],
    )
    assert m959.opening_matches(control, treatment)


def test_opening_matches_zero_root_empty_lists_and_identical_exchange():
    move = {"kind": "exchange", "tiles": "B"}
    control = _state(rack="BBCDKLR", move=move, root_ids=[], visits=[])
    treatment = _state(rack="BBCDKLR", move=move, root_ids=[], visits=[])
    assert m959.opening_matches(control, treatment)


def test_opening_matches_rejects_mismatched_public_state_or_duplicate_treatment_orbits():
    control = _state(move={"kind": "play"}, root_ids=["[(0, 7, 'A', False)]"], visits=[8])
    other_rack = _state(rack="ZZZZZZZ", move={"kind": "play"}, root_ids=["[(7, 0, 'A', False)]"], visits=[8])
    assert not m959.opening_matches(control, other_rack)
    dup = _state(
        move={"kind": "play"},
        root_ids=["[(0, 7, 'A', False)]", "[(7, 0, 'A', False)]"],
        visits=[8, 8],
    )
    assert not m959.opening_matches(
        _state(move={"kind": "play"}, root_ids=["[(0, 7, 'A', False)]", "[(0, 8, 'E', False)]"], visits=[8, 8]),
        dup,
    )
    play = _state(rack="BBCDKLR", move={"kind": "play"}, root_ids=[], visits=[])
    assert not m959.opening_matches(play, play)


def test_command_toggles_only_symmetric_root_support(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(m959, "MASTER_SEED", tmp_path / "master.txt")
    m959.MASTER_SEED.write_text("ab" * 32, encoding="utf-8")
    folder = tmp_path / "cluster"
    folder.mkdir()
    control_cmd, control_env = m959.command(20299135, m959.CONTROL, folder)
    treatment_cmd, treatment_env = m959.command(20299135, m959.TREATMENT, folder)
    flag = "--search-depth2-symmetric-root-support"
    assert flag not in control_cmd
    assert flag in treatment_cmd
    assert control_cmd[control_cmd.index("--macondo-dir") + 1] == str(m959.MACONDO_DATA_ROOT)
    assert control_env["MACONDO_DIR"] == str(m959.MACONDO_DATA_ROOT.resolve())
    assert control_env["MACONDO_DATA_PATH"] == str(m959.MACONDO_DATA_PATH.resolve())
    assert treatment_env["MACONDO_DIR"] == control_env["MACONDO_DIR"]
    assert Path(control_env["MACONDO_CGP_BOT_EXE"]) == m959.HELPER
    assert m959.NATIVE_BINS[m959.CONTROL] == m959.NATIVE_BINS[m959.TREATMENT]
    assert control_env["MITSAKE_SEARCH_PARALLEL_WORKERS"] == "1"
    assert treatment_env["MITSAKE_SEARCH_PARALLEL_WORKERS"] == "1"


def test_command_passes_preregistered_search_settings_explicitly(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(m959, "MASTER_SEED", tmp_path / "master.txt")
    m959.MASTER_SEED.write_text("ab" * 32, encoding="utf-8")
    folder = tmp_path / "cluster"
    folder.mkdir()
    control_cmd, _control_env = m959.command(20299135, m959.CONTROL, folder)
    treatment_cmd, _treatment_env = m959.command(20299135, m959.TREATMENT, folder)
    expected_pairs = (
        ("--search-candidates", "12"),
        ("--search-trials", "8"),
        ("--search-depth2-inner-eval", "score"),
        ("--search-depth2-allocator", "uniform"),
        ("--search-rollout-depth", "2"),
        ("--search-rollout-depth-ms-cap", "6000"),
        ("--search-candidate-pool", "equity_score_union"),
        ("--search-depth2-objective", "spread"),
        ("--search-reply-eval", "max_score"),
        ("--search-rollout-utility", "legacy"),
        ("--search-depth2-transition", "legacy"),
        ("--search-depth2-rack-sampling", "uniform"),
        ("--search-clock-policy", "flat"),
        ("--search-exact-endgame-tile-threshold", "6"),
    )
    for cmd in (control_cmd, treatment_cmd):
        for flag, value in expected_pairs:
            assert cmd[cmd.index(flag) + 1] == value
    assert m959.normalize_arm_command(control_cmd, m959.CONTROL, folder) == m959.normalize_arm_command(
        treatment_cmd, m959.TREATMENT, folder
    )
    settings = m959.protocol_settings()
    assert settings["search_reply_eval"] == "max_score"
    assert settings["search_rollout_utility"] == "legacy"
    assert settings["search_depth2_transition"] == "legacy"
    assert settings["search_depth2_rack_sampling"] == "uniform"
    assert settings["search_clock_policy"] == "flat"
    assert settings["search_depth2_objective"] == "spread"
    assert settings["search_depth2_allocator"] == "uniform"
    assert settings["mitsake_native_workers"] == 1
    assert settings["experiment_id"] == "M-959"
    assert settings["seeds"] == m959.SEEDS


def test_panel_protocol_matches_fail_closed_on_missing_or_mismatch():
    control = m959.expected_panel_settings(m959.CONTROL)
    treatment = m959.expected_panel_settings(m959.TREATMENT)
    assert m959.panel_protocol_matches(control, m959.CONTROL)
    assert m959.panel_protocol_matches(treatment, m959.TREATMENT)
    assert not m959.panel_protocol_matches(control, m959.TREATMENT)
    assert not m959.panel_protocol_matches(treatment, m959.CONTROL)
    missing = dict(control)
    del missing["search_clock_policy"]
    assert not m959.panel_protocol_matches(missing, m959.CONTROL)
    wrong_reply = dict(control)
    wrong_reply["search_reply_eval"] = "max_equity"
    assert not m959.panel_protocol_matches(wrong_reply, m959.CONTROL)
    wrong_utility = dict(control)
    wrong_utility["search_rollout_utility"] = "equity_minus_reply_score"
    assert not m959.panel_protocol_matches(wrong_utility, m959.CONTROL)
    wrong_transition = dict(control)
    wrong_transition["search_depth2_transition"] = "legal_state"
    assert not m959.panel_protocol_matches(wrong_transition, m959.CONTROL)
    wrong_sampling = dict(control)
    wrong_sampling["search_depth2_rack_sampling"] = "bingo_stratified"
    assert not m959.panel_protocol_matches(wrong_sampling, m959.CONTROL)
    wrong_clock = dict(control)
    wrong_clock["search_clock_policy"] = "branch_complexity"
    assert not m959.panel_protocol_matches(wrong_clock, m959.CONTROL)
    wrong_allocator = dict(control)
    wrong_allocator["search_depth2_allocator"] = "progressive_widening"
    assert not m959.panel_protocol_matches(wrong_allocator, m959.CONTROL)
    wrong_objective = dict(control)
    wrong_objective["search_depth2_objective"] = "win_prob"
    assert not m959.panel_protocol_matches(wrong_objective, m959.CONTROL)
    assert not m959.panel_protocol_matches({}, m959.CONTROL)
    assert not m959.panel_protocol_matches(None, m959.CONTROL)


def test_match_path_fail_closed_without_reservation_or_freeze(tmp_path: Path, monkeypatch):
    _isolate_exp(monkeypatch, tmp_path)
    with pytest.raises(RuntimeError, match="fresh seed reservation"):
        m959.require_match_ready(require_freeze=True)
    reservation = tmp_path / "M-959_seed_reservation.json"
    reservation.write_text(json.dumps({
        "experiment_id": "M-959",
        "status": "RESERVED_NOT_INVOKED",
        "cluster_seeds": list(range(20299095, 20299135)),
    }), encoding="utf-8")
    monkeypatch.setattr(m959, "RESERVATION", reservation)
    with pytest.raises(RuntimeError, match="fresh M-959 range"):
        m959.require_match_ready(require_freeze=False)


def test_validate_only_does_not_write(tmp_path: Path, monkeypatch):
    _isolate_exp(monkeypatch, tmp_path)
    monkeypatch.setattr(m959, "current_provenance", lambda include_master_seed=False: {"isolated": True})
    before = {p.name for p in tmp_path.iterdir()}
    payload = m959.validate_only()
    after = {p.name for p in tmp_path.iterdir()}
    assert before == after
    assert payload["validate_only"] is True
    assert payload["wrote_artifacts"] is False
    assert payload["match_ready"] is False
    assert payload["reservation_present"] is False
    assert payload["freeze_present"] is False
    assert payload["settings"]["seeds"] == m959.SEEDS
    assert payload["settings"]["screen_gate"]["thinking_time_ratio_one_sided95_upper_max"] == 1.05
    assert payload["settings"]["limits_seconds"] == {"arm": 21600, "total": 43200}


def test_validate_only_exp_isolation_uses_patched_experiments_dir(tmp_path: Path, monkeypatch):
    experiments = _isolate_exp(monkeypatch, tmp_path)
    monkeypatch.setattr(m959, "current_provenance", lambda include_master_seed=False: {"isolated": True})
    assert m959.other_reservation_collision(m959.SEEDS) is None
    foreign = experiments / "M-958_seed_reservation.json"
    foreign.write_text(json.dumps({
        "experiment_id": "M-958",
        "cluster_seeds": list(range(20299135, 20299175)),
    }), encoding="utf-8")
    payload = m959.validate_only()
    assert payload["reservation_present"] is False
    collision = m959.other_reservation_collision(m959.SEEDS)
    assert collision is not None


def test_completed_arm_wall_sums_control_and_treatment_separately():
    records = [
        {
            "arms": {
                m959.CONTROL: {"elapsed_seconds": 10.25},
                m959.TREATMENT: {"elapsed_seconds": 11.5},
            }
        },
        {
            "arms": {
                m959.CONTROL: {"elapsed_seconds": 5.0},
                m959.TREATMENT: {"elapsed_seconds": 7.25},
            }
        },
    ]
    assert m959.completed_arm_wall_seconds(records) == {
        m959.CONTROL: 15.25,
        m959.TREATMENT: 18.75,
    }
    assert m959.completed_arm_wall_seconds([]) == {
        m959.CONTROL: 0.0,
        m959.TREATMENT: 0.0,
    }


def test_aggregate_arm_cap_includes_current_invocation_not_single_game():
    completed = {m959.CONTROL: 21500.0, m959.TREATMENT: 100.0}
    assert m959.MAX_ARM_SECONDS == 21600
    assert m959.time_cap_stop_reason(
        completed, current_arm=m959.CONTROL, current_elapsed=99.0, global_elapsed=21699.0
    ) is None
    assert (
        m959.time_cap_stop_reason(
            completed, current_arm=m959.CONTROL, current_elapsed=100.0, global_elapsed=21600.0
        )
        == "arm wall cap expired"
    )
    assert m959.time_cap_stop_reason(
        {m959.CONTROL: 0.0, m959.TREATMENT: 0.0},
        current_arm=m959.CONTROL,
        current_elapsed=21599.0,
        global_elapsed=21599.0,
    ) is None
    assert (
        m959.time_cap_stop_reason(
            {m959.CONTROL: 0.0, m959.TREATMENT: 21599.0},
            current_arm=m959.TREATMENT,
            current_elapsed=1.0,
            global_elapsed=100.0,
        )
        == "arm wall cap expired"
    )


def test_aggregate_total_cap_sums_both_arms_plus_current_and_keeps_global(monkeypatch):
    monkeypatch.setattr(m959, "MAX_ARM_SECONDS", 30000)
    completed = {m959.CONTROL: 20000.0, m959.TREATMENT: 23100.0}
    assert m959.MAX_TOTAL_SECONDS == 43200
    assert m959.time_cap_stop_reason(
        completed, current_arm=m959.TREATMENT, current_elapsed=99.0, global_elapsed=100.0
    ) is None
    assert (
        m959.time_cap_stop_reason(
            completed, current_arm=m959.TREATMENT, current_elapsed=100.0, global_elapsed=100.0
        )
        == "aggregate wall cap expired"
    )
    assert (
        m959.time_cap_stop_reason(
            {m959.CONTROL: 1.0, m959.TREATMENT: 1.0},
            current_arm=m959.CONTROL,
            current_elapsed=1.0,
            global_elapsed=43200.0,
        )
        == "global wall cap expired"
    )
    assert m959.time_cap_stop_reason(
        {m959.CONTROL: 1.0, m959.TREATMENT: 1.0},
        current_arm=m959.CONTROL,
        current_elapsed=1.0,
        global_elapsed=43199.0,
    ) is None
