import json
from pathlib import Path

from scripts.m732_collect import ARMS, PROFILES, arm_paths, panel_command


def test_m732_schedule_is_fresh_paired_and_disjoint():
    assert PROFILES == (("macondo-hasty", 20296878), ("macondo-simming", 20296908))
    assert len(ARMS) == 4
    assert set(range(20296878, 20296908)).isdisjoint(range(20296908, 20296938))


def test_m732_panel_command_matches_frozen_conditions(tmp_path: Path):
    command = panel_command("macondo-hasty", "hasty-t2", "equity_softmax_hasty_stream",
                           10.0, 20296878, tmp_path / "panel.json")
    expected = {
        "--games": "30", "--search-trials": "8", "--search-candidates": "12",
        "--search-rollout-depth": "2", "--search-rollout-depth-ms-cap": "6000",
        "--search-candidate-pool": "equity_score_union", "--search-rollout-utility": "legacy",
        "--experiment-id": "M732", "--search-reply-eval": "equity_softmax_hasty_stream",
        "--search-depth2-reply-tau": "10.0",
    }
    for flag, value in expected.items():
        assert command[command.index(flag) + 1] == value
    assert "-u" in command


def test_m732_arm_paths_are_experiment_scoped(tmp_path: Path, monkeypatch):
    monkeypatch.setattr("scripts.m732_collect.EXP", tmp_path)
    paths = arm_paths("macondo-simming", "simming-t6", 20296908)
    assert all("M-732_" in path.name for path in paths.values())
    assert len({path.resolve() for path in paths.values()}) == len(paths)


def test_event_jsonl_is_append_only(tmp_path: Path, monkeypatch):
    from scripts import m732_collect

    journal = tmp_path / "events.jsonl"
    monkeypatch.setattr(m732_collect, "JOURNAL", journal)
    m732_collect.append_event({"event": "one"})
    first = journal.read_bytes()
    m732_collect.append_event({"event": "two"})
    lines = journal.read_text(encoding="utf-8").splitlines()
    assert journal.read_bytes().startswith(first)
    assert [json.loads(line)["event"] for line in lines] == ["one", "two"]


def test_interruption_reconciliation_is_one_shot(tmp_path: Path, monkeypatch):
    from scripts import m732_reconcile

    journal = tmp_path / "events.jsonl"
    manifest = tmp_path / "manifest.json"
    journal.write_text(json.dumps({
        "experiment": "M732", "event": "COLLECTION_STARTED", "collector_pid": 987654321,
        "freeze_sha256": "freeze", "reservation_sha256": "reservation", "plan": [],
    }) + "\n", encoding="utf-8")
    monkeypatch.setattr(m732_reconcile, "JOURNAL", journal)
    monkeypatch.setattr(m732_reconcile, "MANIFEST", manifest)
    monkeypatch.setattr(m732_reconcile, "pid_is_alive", lambda _: False)
    result = m732_reconcile.reconcile()
    assert result["status"] == "INTERRUPTED"
    assert result["all_reserved_seeds_retired"] is True
    assert result["analysis_allowed"] is False
    assert manifest.exists()
    with __import__("pytest").raises(RuntimeError, match="terminal M732 manifest"):
        m732_reconcile.reconcile()
