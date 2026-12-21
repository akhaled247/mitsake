from scripts import m1248_common_world_confirmation as runner
from scripts import m1248_holdout_audit, m1248_view_generation_audit

screen = runner.screen


def test_m1248_config_accepts_current_ex043_turn_schema(monkeypatch):
    row = {
        "seed": 20302635,
        "agent_id": "search",
        "event_type": "completed_decision",
        "turn_index": 2,
        "public_view_before": {"board": []},
    }
    monkeypatch.setattr(screen, "REQUIRED_TURN_ARM", None)
    assert screen._eligible_turn(row, {20302635})
    monkeypatch.setattr(screen, "REQUIRED_TURN_ARM", "champion")
    assert not screen._eligible_turn(row, {20302635})
    for name in ("EXPERIMENT_ID", "PREREG", "FROZEN", "PROGRESS", "RESULTS", "PREHOLDOUT",
                 "MASTER_SEED", "WORLD_COUNT", "MIN_ACTION_CHANGES", "BOOTSTRAP_SEED",
                 "TURN_FILES", "COHORT"):
        monkeypatch.setattr(screen, name, getattr(screen, name))
    runner.configure()
    assert screen.EXPERIMENT_ID == "M1248"
    assert screen.COHORT[0] == ("M1248", 20302635)
    assert screen.COHORT[-1] == ("M1248", 20302658)
    assert screen.REQUIRED_TURN_ARM is None


def test_turn_selector_rejects_nonsearch_or_late_turns(monkeypatch):
    monkeypatch.setattr(screen, "REQUIRED_TURN_ARM", None)
    base = {"seed": 20302635, "agent_id": "search", "event_type": "completed_decision",
            "turn_index": 3, "public_view_before": {}}
    assert screen._eligible_turn(base, {20302635})
    assert not screen._eligible_turn({**base, "turn_index": 4}, {20302635})
    assert not screen._eligible_turn({**base, "agent_id": "macondo-zig-auto"}, {20302635})


def test_m1248_auditors_use_fresh_cohort_and_bootstrap():
    assert m1248_view_generation_audit.BASE_SEED == 20302635
    assert m1248_view_generation_audit.EXPERIMENT_ID == "M1248"
    assert m1248_holdout_audit.BASE_SEED == 20302635
    assert m1248_holdout_audit.EXPERIMENT_ID == "M1248"
    assert m1248_holdout_audit.MASTER_SEED == 12_480_001
    assert m1248_holdout_audit.BOOTSTRAP_SEED == 124_803_001
