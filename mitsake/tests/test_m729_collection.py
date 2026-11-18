import json
import hashlib
import time
from pathlib import Path
import pytest

from scripts.m729_collect import arm_paths, panel_command, verify_amendment_links
from scripts.m729_reconcile import reconcile


def test_m729_arm_paths_are_distinct_and_experiment_scoped(tmp_path: Path):
    first = arm_paths("macondo-hasty", "max-score", 20296818)
    second = arm_paths("macondo-hasty", "shared-t4", 20296818)

    assert first["panel"] != second["panel"]
    assert all("M-729_" in path.name for path in first.values())
    assert first["worker_state"].parent.name == "worker-state"


def test_m729_panel_command_preserves_preregistered_budget():
    command = panel_command(
        "macondo-hasty", "shared-t4", "equity_softmax_stream", 4.0,
        20296818, Path("panel.json"),
    )

    assert "-u" in command
    assert command[command.index("--games") + 1] == "30"
    assert command[command.index("--search-trials") + 1] == "8"
    assert command[command.index("--search-candidates") + 1] == "12"
    assert command[command.index("--search-rollout-depth-ms-cap") + 1] == "6000"
    assert command[command.index("--experiment-id") + 1] == "M729"


def _with_hash(doc: dict, field: str) -> dict:
    value = dict(doc)
    value[field] = hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return value


def test_amendment_chain_requires_canonical_parent_links():
    freeze = _with_hash({"status": "FROZEN_PRE_COLLECTION"}, "freeze_sha256")
    reservation = _with_hash({"implementation_freeze_sha256": freeze["freeze_sha256"]}, "reservation_sha256")
    amendment = _with_hash({"base_freeze_sha256": freeze["freeze_sha256"]}, "amendment_sha256")
    reservation_amendment = _with_hash({
        "base_reservation_sha256": reservation["reservation_sha256"],
        "implementation_freeze_amendment_sha256": amendment["amendment_sha256"],
    }, "amendment_sha256")

    verify_amendment_links(freeze, reservation, amendment, reservation_amendment)
    broken = dict(reservation_amendment, base_reservation_sha256="wrong-parent")
    broken = _with_hash({key: value for key, value in broken.items() if key != "amendment_sha256"}, "amendment_sha256")
    with pytest.raises(RuntimeError, match="base reservation"):
        verify_amendment_links(freeze, reservation, amendment, broken)


def test_reconcile_retires_interrupted_collection_without_relaunch(tmp_path: Path):
    state_path = tmp_path / "worker.json"
    state_path.write_text(json.dumps({
        "status": "RUNNING", "pid": 987654321,
        "heartbeat_monotonic": time.monotonic() - 120,
    }), encoding="utf-8")
    manifest_path = tmp_path / "collection.json"
    manifest_path.write_text(json.dumps({
        "experiment": "M729", "status": "RUNNING", "collector_pid": 987654322,
        "heartbeat_monotonic": time.monotonic() - 120,
        "arms": [
            {"arm": "max-score", "status": "RUNNING", "worker_state_path": str(state_path)},
            {"arm": "shared-t4", "status": "NOT_STARTED"},
        ],
    }), encoding="utf-8")

    result = reconcile(manifest_path, stale_after_seconds=30)

    assert result["status"] == "INTERRUPTED"
    assert result["arms"][0]["status"] == "INTERRUPTED"
    assert result["arms"][1]["status"] == "RETIRED_NOT_STARTED"
    assert "do not relaunch" in result["reconcile_result"]


def test_reconcile_does_not_touch_live_collector(tmp_path: Path):
    manifest_path = tmp_path / "live.json"
    manifest_path.write_text(json.dumps({
        "experiment": "M729", "status": "RUNNING", "collector_pid": __import__("os").getpid(),
        "heartbeat_monotonic": time.monotonic() - 120, "arms": [],
    }), encoding="utf-8")

    result = reconcile(manifest_path, stale_after_seconds=30)

    assert result["status"] == "RUNNING"
    assert "no change" in result["reconcile_result"]
