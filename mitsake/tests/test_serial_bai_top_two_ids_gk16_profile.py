"""Focused tests for the serial BAI frozen-position runner.

Does not run --execute against the engine, matches, benchmarks, or official seeds.
"""

from __future__ import annotations

import json
import math

import pytest

from scripts import serial_bai_top_two_ids_gk16_profile as bai
from scrabble_engine.agents import SearchAgent


def test_attempt_seeds_filter_named_collisions():
    assert bai.ATTEMPT_SEEDS == tuple(range(12_120_101, 12_120_141))
    assert set(bai.ATTEMPT_SEEDS).isdisjoint(range(12_110_101, 12_110_141))
    assert set(bai.ATTEMPT_SEEDS).isdisjoint(range(7_520_001, 7_520_005))
    assert set(bai.ATTEMPT_SEEDS).isdisjoint(range(91_700_101, 91_700_113))
    assert set(bai.ATTEMPT_SEEDS).isdisjoint(range(96_000_101, 96_000_121))
    assert set(bai.ATTEMPT_SEEDS).isdisjoint(range(96_100_101, 96_100_121))
    assert set(bai.ATTEMPT_SEEDS).isdisjoint(range(2_860_101, 2_860_111))
    assert 3_960_001 not in bai.ATTEMPT_SEEDS
    assert 20_299_175 not in bai.ATTEMPT_SEEDS
    assert bai.attempt_is_collision(12_110_101)
    assert bai.attempt_is_collision(20_299_175)
    assert not bai.attempt_is_collision(12_120_101)
    assert bai.seed_exclusion_errors() == []


def test_cli_default_is_validate_only(monkeypatch):
    called = []

    def fake_validate():
        called.append("validate")
        return {"validate_only": True, "wrote_artifacts": False}

    def fake_execute():
        called.append("execute")
        raise AssertionError("execute must not run by default")

    monkeypatch.setattr(bai, "validate_only", fake_validate)
    monkeypatch.setattr(bai, "execute", fake_execute)
    assert bai.main([]) == 0
    assert called == ["validate"]


def test_cli_refuses_execute_when_validate_only_also_set():
    assert bai.main(["--validate-only", "--execute"]) == 2


@pytest.mark.parametrize("preexist_sentinel", [False, True])
def test_validate_only_is_read_only_and_does_not_search(monkeypatch, tmp_path, preexist_sentinel):
    calls: list[str] = []

    def boom(*_args, **_kwargs):
        calls.append("search")
        raise AssertionError("search must not run during validate-only")

    jsonl = tmp_path / "2026-12-11-serial-bai-top-two-ids-gk16-profile.jsonl"
    md_out = tmp_path / "2026-12-11-serial-bai-top-two-ids-gk16-profile.md"
    sentinel = b"serial-bai-validate-only-sentinel\n"
    if preexist_sentinel:
        jsonl.write_bytes(sentinel)
        md_out.write_bytes(sentinel)

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent.choose", boom)
    monkeypatch.setattr("scrabble_engine.agents.GreedyAgent.choose", boom)
    monkeypatch.setattr("scrabble_engine.native_bridge._ensure_trie", boom)
    monkeypatch.setattr(bai, "JSONL_OUT", jsonl)
    monkeypatch.setattr(bai, "MD_OUT", md_out)
    monkeypatch.setattr(bai, "native_pyd_path", lambda: None)
    payload = bai.validate_only()
    assert calls == []
    assert payload["validate_only"] is True
    assert payload["wrote_artifacts"] is False
    assert payload["choose_invoked"] is False
    assert payload["trie_ensured"] is False
    assert payload["official_seed_20299175_used"] is False
    assert payload["official_seed_reserved"] is False
    if preexist_sentinel:
        assert jsonl.read_bytes() == sentinel
        assert md_out.read_bytes() == sentinel
    else:
        assert not jsonl.exists()
        assert not md_out.exists()


def test_arm_configuration_and_rng_derivation():
    control = bai.agent_kwargs("uniform")
    treatment = bai.agent_kwargs("serial_top_two_ids_gk16")
    assert control["candidates"] == treatment["candidates"] == 12
    assert control["trials"] == treatment["trials"] == 256
    assert control["rollout_depth"] == treatment["rollout_depth"] == 2
    assert control["rollout_depth_ms_cap"] == treatment["rollout_depth_ms_cap"] == 120000.0
    assert control["candidate_pool"] == "equity_score_union"
    assert control["search_depth2_allocator"] == "uniform"
    assert treatment["search_depth2_allocator"] == "serial_top_two_ids_gk16"
    assert bai.SAMPLE_MINIMUM == 128
    assert bai.SAMPLE_LIMIT == 3072
    seed = 12_120_101
    assert bai.search_seed(seed) == seed ^ 0x1D5
    assert bai.oracle_rng(seed).random() == __import__("random").Random(seed ^ 0xBA17).random()
    agent = SearchAgent()
    assert agent.search_depth2_allocator == "uniform"
    assert agent.trials != 256
    control_agent = SearchAgent(**control)
    treatment_agent = SearchAgent(**treatment)
    assert control_agent.search_depth2_allocator == "uniform"
    assert treatment_agent.search_depth2_allocator == "serial_top_two_ids_gk16"
    assert treatment_agent.rollout_depth_ms_cap == 120000.0
    assert control_agent.diagnostic_fixed_root_keys is None
    assert treatment_agent.diagnostic_fixed_root_keys is None


def test_abba_call_order_and_cap_invalidates_position():
    assert bai.arm_order(0) == ("control", "treatment")
    assert bai.arm_order(1) == ("treatment", "control")
    assert [bai.arm_order(i) for i in range(5)] == [
        ("control", "treatment"),
        ("treatment", "control"),
        ("control", "treatment"),
        ("treatment", "control"),
        ("control", "treatment"),
    ]


def test_privacy_scan_rejects_board_rack_action():
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({"board": "x"})
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({"chosen_rack": "ABCDEFG"})
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({"opponent_rack_size": 7})
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({"side_to_move_rack_nonempty": True})
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({"action": "8A QI"})
    with pytest.raises(bai.InvalidCycle, match="privacy_value"):
        bai.assert_privacy({"note": "rack=ABCDEFG"})
    with pytest.raises(bai.InvalidCycle, match="privacy_value"):
        bai.assert_privacy({"note": "play 8A QI"})
    eligibility = {
        "bag_count": 41,
        "legal_root_count": 12,
        "bag_empty_exact": False,
        "side_to_move_tiles_nonempty": True,
        "opponent_tile_count": 7,
    }
    bai.assert_privacy(eligibility)
    bai.assert_privacy(
        {
            "stage": "fixture_frozen",
            "fixture_digest": "abc",
            "chosen_index": 3,
            "oracle_mu": [1.0],
            "eligibility": eligibility,
            "root_id_digests": [f"d{i}" for i in range(12)],
        }
    )


def _stub_decision(allocator: str, timed: bool, cap_hit: bool = False, full: int = 3072):
    clocks = bai.empty_clocks()
    if timed:
        clocks = {
            "wall_seconds": 2.0 if allocator == "uniform" else 1.5,
            "process_time_seconds": 2.0 if allocator == "uniform" else 1.5,
            "psutil_user_system_sum_seconds": 2.0 if allocator == "uniform" else 1.5,
        }
    return {
        "allocator": allocator,
        "timed": timed,
        "chosen_index": 0,
        "chosen_key_digest": "d",
        "full_trials": full if allocator == "uniform" else 1536,
        "bai_samples_scheduled": 0 if allocator == "uniform" else 1536,
        "bai_samples_folded": 0 if allocator == "uniform" else 1536,
        "bai_trials_full": 0 if allocator == "uniform" else 1536,
        "bai_trials_fallback": 0,
        "bai_stop_reason": "" if allocator == "uniform" else "gk16",
        "cap_hit": cap_hit,
        "visit_count": 12,
        "root_id_digests": [str(i) for i in range(12)],
        **clocks,
    }


def _stub_execute(monkeypatch, tmp_path, *, run_decision=None, expire_stage=None, write_fail=False):
    jsonl = tmp_path / "2026-12-11-serial-bai-top-two-ids-gk16-profile.jsonl"
    md_out = tmp_path / "2026-12-11-serial-bai-top-two-ids-gk16-profile.md"
    monkeypatch.setattr(bai, "JSONL_OUT", jsonl)
    monkeypatch.setattr(bai, "MD_OUT", md_out)
    monkeypatch.setattr(bai, "seed_exclusion_errors", lambda: [])
    monkeypatch.setattr(
        bai,
        "provenance",
        lambda: {
            "git_head": "test",
            "git_dirty": True,
            "official_seed_20299175_used": False,
            "oracle_outcome_matrix_field": bai.ORACLE_MATRIX_FIELD,
            "oracle_outcome_matrix_shape": [bai.CANDIDATE_WIDTH, bai.N_ORACLE_WORLDS],
            "oracle_matrix_row_order": bai.ORACLE_MATRIX_ROW_ORDER,
            "oracle_matrix_col_order": bai.ORACLE_MATRIX_COL_ORDER,
            "oracle_matrix_cell": bai.ORACLE_MATRIX_CELL,
            "nested_oracle_bootstrap_B": bai.BOOTSTRAP_B,
            "nested_oracle_bootstrap_seed": bai.BOOTSTRAP_SEED,
            "nested_oracle_bootstrap_outer": "resample_positions_with_replacement",
            "nested_oracle_bootstrap_inner": "resample_oracle_world_columns_with_replacement",
            "nested_oracle_bootstrap_statistic": (
                "mean_control_minus_treatment_regret_from_resampled_oracle_means"
            ),
            "nested_oracle_bootstrap_reproduction": (
                "For each of B=10000 draws with random.Random(0): sample 12 position "
                "indices with replacement; for each sampled position, sample 64 world "
                "column indices with replacement from oracle_outcome_matrix; recompute "
                "per-root means over those columns; regret uses those means and the "
                "serialized chosen_index lists; percentile CI uses indices "
                "int(0.025*(B-1)) and int(0.975*(B-1)) on the sorted bootstrap means."
            ),
        },
    )
    monkeypatch.setattr(bai, "native_pyd_path", lambda: None)

    class _Lex:
        def __len__(self):
            return bai.WORD_COUNT

    monkeypatch.setattr(
        "scrabble_engine.lexicon.get_cached_lexicon", lambda *_a, **_k: _Lex()
    )
    clock = {"t": 0.0}
    monkeypatch.setattr(bai.time, "monotonic", lambda: clock["t"])
    seeds_seen: list[int] = []

    def fake_build(_lex, seed, watchdog=None):
        bai.check_watchdog(watchdog, "fixture_construction")
        if expire_stage == "fixture_construction":
            clock["t"] = bai.WATCHDOG_S
            bai.check_watchdog(watchdog, "fixture_construction")
        seeds_seen.append(seed)
        frozen_game = object()
        return frozen_game, {"ok": True, "legal_root_count": 12}

    def fake_freeze(*_a, **_k):
        if expire_stage == "fixture_freeze":
            clock["t"] = bai.WATCHDOG_S
            bai.check_watchdog(_k.get("watchdog") or _a[-1], "fixture_freeze")
        return {
            "board": b"",
            "rack_counts": [0] * 27,
            "unseen": [("A", 20)],
            "candidate_keys": [[(i, 0, 0, False)] for i in range(12)],
            "candidate_key_digests": [bai.key_digest([(i, 0, 0, False)]) for i in range(12)],
            "pool": ["A"] * 20,
            "digest": "digest",
            "lexicon": None,
            "view": object(),
            "game": object(),
        }

    def fake_oracle(frozen, fixture_seed, watchdog):
        bai.check_watchdog(watchdog, "oracle")
        return [[float(c) + w * 0.01 for w in range(64)] for c in range(12)]

    def default_decision(frozen, allocator, fixture_seed, timed, watchdog):
        bai.check_watchdog(watchdog, f"arm_{allocator}")
        if expire_stage == "arm" and timed:
            clock["t"] = bai.WATCHDOG_S
            bai.check_watchdog(watchdog, f"arm_{allocator}")
        return _stub_decision(allocator, timed)

    monkeypatch.setattr(bai, "build_fixture", fake_build)
    monkeypatch.setattr(bai, "freeze_roots", fake_freeze)
    monkeypatch.setattr(bai, "oracle_matrix", fake_oracle)
    monkeypatch.setattr(bai, "run_decision", run_decision or default_decision)
    if write_fail:
        def boom_write(*_a, **_k):
            raise RuntimeError("atomic write failed")

        monkeypatch.setattr(bai, "atomic_write_outputs", boom_write)
    return jsonl, md_out, seeds_seen, clock


def test_execute_call_order_warmup_then_abba(monkeypatch, tmp_path):
    calls: list[tuple] = []

    def fake_decision(frozen, allocator, fixture_seed, timed, watchdog):
        bai.check_watchdog(watchdog, f"arm_{allocator}")
        calls.append((allocator, timed, fixture_seed))
        return _stub_decision(allocator, timed)

    jsonl, md_out, seeds_seen, _clock = _stub_execute(
        monkeypatch, tmp_path, run_decision=fake_decision
    )
    payload = bai.execute()
    assert payload["status"] in {"SUPPORT", "NOT_SUPPORTED"}
    assert payload["wrote_artifacts"] is True
    assert jsonl.is_file() and md_out.is_file()
    assert seeds_seen[:12] == list(bai.ATTEMPT_SEEDS[:12])
    first = calls[:11]
    assert first[0] == ("uniform", False, bai.ATTEMPT_SEEDS[0])
    timed = first[1:]
    expected = []
    for i in range(5):
        for arm in bai.arm_order(i):
            expected.append(("uniform" if arm == "control" else "serial_top_two_ids_gk16", True, bai.ATTEMPT_SEEDS[0]))
    assert timed == expected
    for line in jsonl.read_text(encoding="utf-8").splitlines():
        bai.assert_privacy(json.loads(line))


def test_timed_cap_hit_invalidates_without_support_verdict(monkeypatch, tmp_path):
    def fake_decision(frozen, allocator, fixture_seed, timed, watchdog):
        bai.check_watchdog(watchdog, f"arm_{allocator}")
        return _stub_decision(allocator, timed, cap_hit=timed)

    jsonl, md_out, _seeds, _clock = _stub_execute(
        monkeypatch, tmp_path, run_decision=fake_decision
    )
    payload = bai.execute()
    assert payload["status"] == "INVALID"
    assert "position_invalid" in payload["invalid_reason"]
    text = md_out.read_text(encoding="utf-8")
    assert "status: INVALID" in text
    assert "SUPPORT" not in text
    raw = jsonl.read_text(encoding="utf-8")
    assert '"verdict": "INVALID"' in raw or "INVALID" in raw
    assert '"verdict": "SUPPORT"' not in raw
    assert '"verdict": "NOT_SUPPORTED"' not in raw


def test_watchdog_incomplete_does_not_peek_or_summarize_gates(monkeypatch, tmp_path):
    jsonl, md_out, _seeds, _clock = _stub_execute(
        monkeypatch, tmp_path, expire_stage="fixture_construction"
    )
    payload = bai.execute()
    assert payload["status"] == "INCOMPLETE"
    assert payload["stop_stage"] == "fixture_construction"
    text = md_out.read_text(encoding="utf-8")
    assert "status: INCOMPLETE" in text
    assert "verdict" not in text
    assert "SUPPORT" not in text
    assert "NOT_SUPPORTED" not in text
    raw = jsonl.read_text(encoding="utf-8")
    assert "incomplete" in raw
    assert "mean_delta" not in raw


def test_atomic_write_failure_leaves_no_complete_artifacts(monkeypatch, tmp_path):
    jsonl, md_out, _seeds, _clock = _stub_execute(monkeypatch, tmp_path, write_fail=True)
    with pytest.raises(RuntimeError, match="atomic write failed"):
        bai.execute()
    assert not jsonl.exists()
    assert not md_out.exists()
    assert not list(tmp_path.glob("*.tmp"))


def test_bootstrap_gates_match_prereg_exactly():
    matrix = [[10.0 if c == 0 else 9.0] * 64 for c in range(12)]
    positions = []
    for _ in range(12):
        positions.append(
            {
                "oracle_matrix": matrix,
                "control_chosen": [1] * 5,
                "treatment_chosen": [0] * 5,
                "trial_ratio": 0.9,
                "wall_ratio": 0.9,
                "cpu_ratio": 0.9,
                "delta": 1.0,
            }
        )
    summary = bai.bootstrap_summary(positions)
    assert summary["mean_delta"] == pytest.approx(1.0)
    assert summary["gate_a"] is True
    assert summary["gate_b"] is True
    assert summary["verdict"] == "SUPPORT"

    weak = []
    for _ in range(12):
        weak.append(
            {
                "oracle_matrix": matrix,
                "control_chosen": [0] * 5,
                "treatment_chosen": [1] * 5,
                "trial_ratio": 1.2,
                "wall_ratio": 1.2,
                "cpu_ratio": 1.2,
                "delta": -2.0,
            }
        )
    denied = bai.bootstrap_summary(weak)
    assert denied["gate_a"] is False
    assert denied["gate_b"] is False
    assert denied["verdict"] == "NOT_SUPPORTED"


def test_missing_metric_fails_closed():
    with pytest.raises(bai.InvalidCycle, match="missing_or_nonfinite"):
        bai.position_cost_ratio([1.0] * 5, [math.nan] * 5)
    with pytest.raises(bai.InvalidCycle, match="n_lt_12"):
        bai.bootstrap_summary([])


def test_overwrite_refusal_does_not_mutate(tmp_path, monkeypatch):
    jsonl = tmp_path / "2026-12-11-serial-bai-top-two-ids-gk16-profile.jsonl"
    md_out = tmp_path / "2026-12-11-serial-bai-top-two-ids-gk16-profile.md"
    jsonl.write_text("keep\n", encoding="utf-8")
    md_out.write_text("keep\n", encoding="utf-8")
    monkeypatch.setattr(bai, "JSONL_OUT", jsonl)
    monkeypatch.setattr(bai, "MD_OUT", md_out)
    payload = bai.execute()
    assert payload["status"] == "INVALID"
    assert payload["wrote_artifacts"] is False
    assert jsonl.read_text(encoding="utf-8") == "keep\n"
    assert md_out.read_text(encoding="utf-8") == "keep\n"


def _frozen_keys():
    return [[(i, 0, 0, False)] for i in range(12)]


def test_run_decision_maps_frozen_root_and_rejects_width_mismatch(monkeypatch):
    monkeypatch.setattr(bai.time, "monotonic", lambda: 0.0)
    keys = _frozen_keys()
    digests = [bai.key_digest(key) for key in keys]

    class _Move:
        placements = []

    class _Stats:
        depth2_candidate_visits = [1] * 12
        depth2_candidate_root_ids = list(digests)
        depth2_selected_candidate_index = 0
        depth2_trials_full = 3072
        depth2_cap_hit = False
        bai_samples_scheduled = 0
        bai_samples_folded = 0
        bai_trials_full = 0
        bai_trials_fallback = 0
        bai_stop_reason = ""

    class _Agent:
        last_stats = _Stats()
        diagnostic_fixed_root_keys = None

        def __init__(self, *args, **kwargs):
            self.kwargs = kwargs

        def choose(self, _view):
            return _Move()

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent", _Agent)
    monkeypatch.setattr(bai, "native_key", lambda _move: keys[0])
    frozen = {
        "view": object(),
        "candidate_keys": keys,
        "candidate_key_digests": digests,
    }
    watchdog = {"start": 0.0}  # paired with patched monotonic() == 0.0
    row = bai.run_decision(frozen, "uniform", 12_120_101, False, watchdog)
    assert row["chosen_index"] == 0
    assert row["visit_count"] == 12
    assert row["allocator"] == "uniform"
    assert row["root_id_digests"] == digests

    _Stats.depth2_candidate_visits = [1] * 13
    with pytest.raises(bai.InvalidCycle, match="inconsistent_root_width"):
        bai.run_decision(frozen, "uniform", 12_120_101, False, watchdog)

    class _BaiStats:
        depth2_candidate_visits = [1] * 12
        depth2_candidate_root_ids = list(digests)
        depth2_selected_candidate_index = 0
        depth2_trials_full = 10
        depth2_cap_hit = False
        bai_samples_scheduled = 12
        bai_samples_folded = 0
        bai_trials_full = 0
        bai_trials_fallback = 0
        bai_stop_reason = "trial_error"

    class _BaiAgent(_Agent):
        last_stats = _BaiStats()

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent", _BaiAgent)
    _Stats.depth2_candidate_visits = [1] * 12
    with pytest.raises(bai.InvalidCycle, match="trial_error"):
        bai.run_decision(frozen, "serial_top_two_ids_gk16", 12_120_101, False, watchdog)


def test_both_arms_receive_exact_same_frozen_root_identities(monkeypatch):
    monkeypatch.setattr(bai.time, "monotonic", lambda: 0.0)
    keys = _frozen_keys()
    digests = [bai.key_digest(key) for key in keys]
    pinned: list[list] = []

    class _Move:
        placements = []

    class _Stats:
        def __init__(self):
            self.depth2_candidate_visits = [1] * 12
            self.depth2_candidate_root_ids = list(digests)
            self.depth2_selected_candidate_index = 0
            self.depth2_trials_full = 3072
            self.depth2_cap_hit = False
            self.bai_samples_scheduled = 1536
            self.bai_samples_folded = 1536
            self.bai_trials_full = 1536
            self.bai_trials_fallback = 0
            self.bai_stop_reason = "gk16"

    class _Agent:
        def __init__(self, *args, **kwargs):
            self.kwargs = kwargs
            self.diagnostic_fixed_root_keys = None
            self.last_stats = _Stats()
            if kwargs.get("search_depth2_allocator") == "uniform":
                self.last_stats.bai_samples_scheduled = 0
                self.last_stats.bai_samples_folded = 0
                self.last_stats.bai_trials_full = 0
                self.last_stats.bai_stop_reason = ""

        def choose(self, _view):
            pinned.append(list(self.diagnostic_fixed_root_keys))
            self.last_stats.depth2_candidate_root_ids = [
                bai.key_digest(key) for key in self.diagnostic_fixed_root_keys
            ]
            self.last_stats.depth2_candidate_visits = [1] * len(self.diagnostic_fixed_root_keys)
            return _Move()

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent", _Agent)
    monkeypatch.setattr(bai, "native_key", lambda _move: keys[0])
    frozen = {
        "view": object(),
        "candidate_keys": keys,
        "candidate_key_digests": digests,
    }
    watchdog = {"start": 0.0}
    control = bai.run_decision(frozen, "uniform", 12_120_101, False, watchdog)
    treatment = bai.run_decision(
        frozen, "serial_top_two_ids_gk16", 12_120_101, False, watchdog
    )
    assert len(pinned) == 2
    assert pinned[0] == pinned[1] == keys
    assert control["root_id_digests"] == treatment["root_id_digests"] == digests
    assert control["visit_count"] == treatment["visit_count"] == 12
    bai.assert_privacy(bai.persistable_decision(control))
    bai.assert_privacy(bai.persistable_decision(treatment))

    shuffled = list(digests)
    shuffled[0], shuffled[1] = shuffled[1], shuffled[0]

    class _Mismatch(_Agent):
        def choose(self, _view):
            self.last_stats.depth2_candidate_root_ids = shuffled
            self.last_stats.depth2_candidate_visits = [1] * 12
            return _Move()

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent", _Mismatch)
    with pytest.raises(bai.InvalidCycle, match="root_identity_mismatch"):
        bai.run_decision(frozen, "uniform", 12_120_101, False, watchdog)


def _stub_oracle_matrix():
    return [[float(c) + w * 0.01 for w in range(64)] for c in range(12)]


def test_oracle_outcome_matrix_jsonl_round_trip_12x64(monkeypatch, tmp_path):
    expected = _stub_oracle_matrix()
    jsonl, _md_out, _seeds, _clock = _stub_execute(monkeypatch, tmp_path)
    payload = bai.execute()
    assert payload["wrote_artifacts"] is True
    oracle_rows = []
    for line in jsonl.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("stage") == "oracle":
            oracle_rows.append(row)
    assert len(oracle_rows) == 12
    digests = [bai.key_digest([(i, 0, 0, False)]) for i in range(12)]
    for row in oracle_rows:
        assert row["oracle_matrix_shape"] == [12, 64]
        assert row["oracle_matrix_row_order"] == "frozen_candidate_index"
        assert row["oracle_matrix_col_order"] == "oracle_world_index"
        assert row["oracle_matrix_cell"] == "scalar_legacy_depth2_trial_value"
        assert row["candidate_key_digests"] == digests
        matrix = row["oracle_outcome_matrix"]
        assert len(matrix) == 12
        assert all(len(worlds) == 64 for worlds in matrix)
        assert matrix == expected
        round_tripped = json.loads(json.dumps(row, sort_keys=True))
        loaded = bai.load_oracle_outcome_matrix(round_tripped)
        assert loaded == expected
        assert loaded[0][0] == expected[0][0]
        assert loaded[11][63] == expected[11][63]
        assert "board" not in row
        assert "rack" not in json.dumps(row)
        assert "draw" not in json.dumps(row).lower()


def test_privacy_scan_accepts_scalar_oracle_matrix_and_rejects_private_fields():
    digests = [bai.key_digest([(i, 0, 0, False)]) for i in range(12)]
    payload = {
        "stage": "oracle",
        "fixture_digest": "abc",
        "oracle_mu": [float(c) + 0.01 * 63 / 2 for c in range(12)],
        **bai.serialize_oracle_outcome_payload(_stub_oracle_matrix(), digests),
    }
    bai.assert_privacy(payload)
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({**payload, "board": "x"})
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({**payload, "opponent_rack": ["A"] * 7})
    with pytest.raises(bai.InvalidCycle, match="privacy_key"):
        bai.assert_privacy({**payload, "action": "8A QI"})
    with pytest.raises(bai.InvalidCycle, match="privacy_value"):
        bai.assert_privacy({**payload, "note": "rack=ABCDEFG"})


def test_nested_oracle_ci_from_serialized_matrix_matches_runner(monkeypatch, tmp_path):
    jsonl, md_out, _seeds, _clock = _stub_execute(monkeypatch, tmp_path)
    payload = bai.execute()
    assert payload["wrote_artifacts"] is True
    rows = [json.loads(line) for line in jsonl.read_text(encoding="utf-8").splitlines()]
    summary_row = next(row for row in rows if row.get("stage") == "summary")
    reconstructed = bai.positions_from_jsonl_rows(rows)
    for position in reconstructed:
        assert position["oracle_matrix"] == _stub_oracle_matrix()
        assert len(position["control_chosen"]) == 5
        assert len(position["treatment_chosen"]) == 5
    recomputed = bai.bootstrap_summary(reconstructed)
    assert recomputed["mean_delta"] == summary_row["mean_delta"]
    assert recomputed["delta_ci"] == summary_row["delta_ci"]
    assert recomputed["folded_full_trial_geomean"] == summary_row["folded_full_trial_geomean"]
    assert recomputed["folded_full_trial_ci"] == summary_row["folded_full_trial_ci"]
    assert recomputed["wall_geomean"] == summary_row["wall_geomean"]
    assert recomputed["wall_ci"] == summary_row["wall_ci"]
    assert recomputed["cpu_process_time_geomean"] == summary_row["cpu_process_time_geomean"]
    assert recomputed["cpu_ci"] == summary_row["cpu_ci"]
    assert recomputed["gate_a"] == summary_row["gate_a"]
    assert recomputed["gate_b"] == summary_row["gate_b"]
    assert recomputed["verdict"] == summary_row["verdict"]
    prov = summary_row["provenance"]
    assert prov["nested_oracle_bootstrap_B"] == 10_000
    assert prov["nested_oracle_bootstrap_seed"] == 0
    assert prov["oracle_outcome_matrix_shape"] == [12, 64]
    md_text = md_out.read_text(encoding="utf-8")
    assert "oracle_outcome_matrix: 12 roots x 64 worlds" in md_text
    assert "nested_oracle_bootstrap: B=10000 seed=0" in md_text
