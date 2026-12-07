"""Guards for the root AGENTS.md baseline harness (no live panel)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
MODULE_PATH = REPO / "benchmarks" / "benchmark.py"

RESERVED_BLOCK = """
## Root AGENTS.md harness seed lifecycle

Exact `base_seed` and `games` must be listed below with status `RESERVED_NOT_INVOKED`
before `benchmarks/benchmark.py` may launch a match. `--overwrite` never reuses seeds.

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20999001 | 4 | 20999004 | RESERVED_NOT_INVOKED | test reservation |
"""

CONSUMED_BLOCK = """
## Root AGENTS.md harness seed lifecycle

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20298311 | 4 | 20298314 | CONSUMED | first baseline |
"""

INVOKED_BLOCK = """
## Root AGENTS.md harness seed lifecycle

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20999001 | 4 | 20999004 | INVOKED_RETIRED | crashed before JSON |
"""

HEADER_ONLY_BLOCK = """
## Root AGENTS.md harness seed lifecycle

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
"""

NO_TABLE_BLOCK = """
# seeds

P0 held out. No harness lifecycle section here.
"""


def _load_harness():
    spec = importlib.util.spec_from_file_location("root_benchmark_harness", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_registry(path: Path, body: str) -> Path:
    path.write_bytes(body.encode("utf-8"))
    return path


def _row_status(harness, registry: Path, base_seed: int, games: int) -> str | None:
    rows = harness.parse_lifecycle_rows(harness.read_registry_text(registry))
    match = next((row for row in rows if row["base_seed"] == base_seed and row["games"] == games), None)
    return None if match is None else match["status"]


def _bind_temp_harness(harness, monkeypatch, registry: Path, experiments: Path) -> None:
    experiments.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(harness, "running_under_mitsake_venv", lambda: True)
    monkeypatch.setattr(harness, "SEED_REGISTRY", registry)
    monkeypatch.setattr(harness, "EXPERIMENTS_DIR", experiments)
    monkeypatch.setattr(harness, "venv_python", lambda: Path(sys.executable))
    monkeypatch.setattr(
        harness,
        "worktree_identity",
        lambda _repo: {
            "git_revision": "test",
            "dirty": True,
            "status_porcelain": " M x",
            "patch_sha256": "abc",
        },
    )
    monkeypatch.setattr(
        harness,
        "measure_legal_play_generations",
        lambda **_kwargs: {
            "legal_plays_per_sec": 12.5,
            "timed_wall_seconds": 0.1,
            "lexicon": "nwl23",
            "lexicon_path": "x",
            "engine_mode": "rust",
            "native_movegen": True,
        },
    )


def test_missing_base_seed_and_games_fail(monkeypatch):
    harness = _load_harness()
    monkeypatch.setattr(harness, "running_under_mitsake_venv", lambda: True)
    with pytest.raises(SystemExit):
        harness.main([])
    with pytest.raises(SystemExit):
        harness.main(["--games", "4"])
    with pytest.raises(SystemExit):
        harness.main(["--base-seed", "20999001"])


def test_registry_read_rejects_invalid_utf8(tmp_path: Path):
    harness = _load_harness()
    path = tmp_path / "benchmark-seeds.md"
    path.write_bytes(b"12-action \xd7 3-model\n" + RESERVED_BLOCK.encode("utf-8"))
    with pytest.raises(UnicodeDecodeError):
        harness.read_registry_text(path)


def test_seed_registry_file_is_strict_utf8():
    harness = _load_harness()
    raw = harness.SEED_REGISTRY.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    raw.decode("utf-8")
    assert b"\xd7" not in raw
    text = harness.read_registry_text(harness.SEED_REGISTRY)
    assert "12-action \u00d7 3-model" in text or "12-action × 3-model" in text


def test_unregistered_block_is_refused(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    err = harness.seed_block_error(
        20999101,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "unregistered" in err.lower()


def test_consumed_block_is_refused(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", CONSUMED_BLOCK)
    err = harness.seed_block_error(
        20298311,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "consumed" in err.lower()


def test_rejects_p0_and_m952_and_short_series(tmp_path: Path):
    harness = _load_harness()
    p0_registry = _write_registry(
        tmp_path / "p0.md",
        RESERVED_BLOCK.replace("20999001", "20261601").replace("20999004", "20261604"),
    )
    m952_registry = _write_registry(
        tmp_path / "m952.md",
        RESERVED_BLOCK.replace("20999001", "20298111").replace("20999004", "20298114"),
    )
    experiments = tmp_path / "experiments"
    assert "P0" in (
        harness.seed_block_error(20261601, 4, registry_path=p0_registry, experiments_dir=experiments)
        or ""
    )
    assert "M952" in (
        harness.seed_block_error(20298111, 4, registry_path=m952_registry, experiments_dir=experiments)
        or ""
    )
    assert "at least 2" in (
        harness.seed_block_error(
            20999001,
            1,
            registry_path=_write_registry(tmp_path / "short.md", RESERVED_BLOCK),
            experiments_dir=experiments,
        )
        or ""
    )


def test_overwrite_does_not_bypass_consumed_reuse_guard(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", CONSUMED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    artifact, panel = harness.artifact_paths(experiments, 20298311, 4)
    artifact.write_text(
        json.dumps({"seeds": {"base_seed": 20298311, "games": 4, "game_seeds": [20298311]}}),
        encoding="utf-8",
    )
    panel.write_text("{}", encoding="utf-8")
    err = harness.seed_block_error(
        20298311,
        4,
        registry_path=registry,
        experiments_dir=experiments,
        overwrite=True,
    )
    assert err is not None
    assert "overwrite" not in err.lower() or "reuse" in err.lower() or "consumed" in err.lower()
    assert "consumed" in err.lower() or "reuse" in err.lower()


def test_artifact_record_refuses_seed_even_if_table_still_reserved(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    leftover = experiments / "BENCH-root-harness-20999001.json"
    leftover.write_text(
        json.dumps(
            {
                "seeds": {
                    "base_seed": 20999001,
                    "games": 4,
                    "game_seeds": [20999001, 20999002, 20999003, 20999004],
                }
            }
        ),
        encoding="utf-8",
    )
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
        overwrite=True,
    )
    assert err is not None
    assert "consumed" in err.lower() or "reuse" in err.lower() or "artifact" in err.lower()


def test_dynamic_artifact_names_include_seed_and_games():
    harness = _load_harness()
    experiments = Path("/tmp/experiments")
    artifact, panel = harness.artifact_paths(experiments, 20999001, 4)
    assert artifact.name == "BENCH-root-harness-20999001.json"
    assert panel.name == "BENCH-champion_vs_heuristic_20999001_4games.json"
    assert "20999001" in str(artifact)
    assert "4games" in panel.name


def test_stdout_report_records_cli_seed_args():
    harness = _load_harness()
    artifact, panel = harness.artifact_paths(Path("experiments"), 20999001, 4)
    report = harness.build_stdout_report(
        moves_per_sec=12.5,
        score_rate=0.5,
        identity={"git_revision": "abc", "dirty": False, "patch_sha256": "d", "status_porcelain": ""},
        movegen={"lexicon": "nwl23", "lexicon_path": "x", "engine_mode": "rust", "native_movegen": True},
        match_report={"score_rate": 0.5, "games": 4},
        match_wall=1.0,
        artifact_path=artifact,
        panel_json_path=panel,
        base_seed=20999001,
        games=4,
    )
    assert report["cli"]["base_seed"] == 20999001
    assert report["cli"]["games"] == 4
    assert report["cli"]["search_rollout_depth"] == 1
    assert report["budgets"]["search_rollout_depth"] == 1
    assert report["seeds"]["base_seed"] == 20999001
    assert report["seeds"]["games"] == 4
    assert report["seeds"]["game_seeds"] == [20999001, 20999002, 20999003, 20999004]
    assert report["artifact_path"] == str(artifact)
    assert report["panel_json_path"] == str(panel)
    assert "depth 1" in report["opponent"]


def test_stdout_report_records_configured_search_rollout_depth():
    harness = _load_harness()
    artifact, panel = harness.artifact_paths(Path("experiments"), 20999001, 4)
    report = harness.build_stdout_report(
        moves_per_sec=12.5,
        score_rate=0.5,
        identity={"git_revision": "abc", "dirty": False, "patch_sha256": "d", "status_porcelain": ""},
        movegen={"lexicon": "nwl23", "lexicon_path": "x", "engine_mode": "rust", "native_movegen": True},
        match_report={"score_rate": 0.5, "games": 4, "search_rollout_depth": 2},
        match_wall=1.0,
        artifact_path=artifact,
        panel_json_path=panel,
        base_seed=20999001,
        games=4,
        search_rollout_depth=2,
    )
    assert report["cli"]["search_rollout_depth"] == 2
    assert report["budgets"]["search_rollout_depth"] == 2
    assert "depth 2" in report["opponent"]
    assert report["budgets"]["candidates"] == 6
    assert report["budgets"]["trials"] == 4
    assert report["budgets"]["search_reply_eval"] == "max_score"
    assert report["budgets"]["search_rollout_utility"] == "legacy"


def test_validate_only_accepts_fresh_registered_block(tmp_path: Path, monkeypatch):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    before = registry.read_bytes()
    _bind_temp_harness(harness, monkeypatch, registry, experiments)
    code = harness.main(["--base-seed", "20999001", "--games", "4", "--validate-only"])
    assert code == 0
    assert registry.read_bytes() == before
    assert _row_status(harness, registry, 20999001, 4) == "RESERVED_NOT_INVOKED"


def test_refuse_overwrite_without_flag(tmp_path: Path):
    harness = _load_harness()
    target = tmp_path / "artifact.json"
    target.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        harness.refuse_overwrite(target, overwrite=False)
    harness.refuse_overwrite(target, overwrite=True)


def test_missing_metrics_fail_nonzero():
    harness = _load_harness()
    with pytest.raises(SystemExit, match="moves/sec"):
        harness.require_leg_metrics(0, 0.5)
    with pytest.raises(SystemExit, match="score_rate"):
        harness.require_leg_metrics(12.0, None)


def test_macondo_field_is_skip_not_zero():
    harness = _load_harness()
    assert "0.0%" not in harness.MACONDO_SKIP_REASON
    assert "heuristic" in harness.OPPONENT_LABEL
    assert "Macondo" not in harness.OPPONENT_LABEL or "not Macondo" in harness.MACONDO_SKIP_REASON


def test_invoked_retired_is_blocked(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", INVOKED_BLOCK)
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
        overwrite=True,
    )
    assert err is not None
    assert "INVOKED_RETIRED" in err or "invoked_retired" in err.lower()
    assert "INVOKED_RETIRED" in harness.BLOCKED_STATUSES


def test_missing_lifecycle_table_rejects_execution(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", NO_TABLE_BLOCK)
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "lifecycle table missing" in err.lower()
    assert "unregistered" not in err.lower()


def test_malformed_lifecycle_table_rejects_execution(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", HEADER_ONLY_BLOCK)
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "lifecycle table malformed" in err.lower()
    assert "unregistered" not in err.lower()


def test_successful_match_marks_invoked_then_consumed(tmp_path: Path, monkeypatch):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    _bind_temp_harness(harness, monkeypatch, registry, experiments)
    seen: list[str] = []
    captured_cmd: list[str] = []

    def fake_run(cmd, **_kwargs):
        seen.append(_row_status(harness, registry, 20999001, 4) or "")
        if cmd[:1] == ["git"]:
            raise AssertionError("git subprocess should be mocked away")
        captured_cmd[:] = list(cmd)
        json_out = Path(cmd[cmd.index("--json-out") + 1])
        depth = int(cmd[cmd.index("--search-rollout-depth") + 1])
        json_out.write_text(
            json.dumps({"score_rate": 0.5, "games": 4, "search_rollout_depth": depth}),
            encoding="utf-8",
        )
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(harness.subprocess, "run", fake_run)
    code = harness.main(["--base-seed", "20999001", "--games", "4"])
    assert code == 0
    artifact = experiments / "BENCH-root-harness-20999001.json"
    payload = json.loads(artifact.read_text(encoding="utf-8"))
    assert payload["cli"]["search_rollout_depth"] == 1
    assert payload["budgets"]["search_rollout_depth"] == 1
    assert captured_cmd[captured_cmd.index("--search-rollout-depth") + 1] == "1"
    assert seen == ["INVOKED_RETIRED"]
    assert _row_status(harness, registry, 20999001, 4) == "CONSUMED"
    assert "RESERVED_NOT_INVOKED" not in harness.read_registry_text(registry).split("20999001")[1][:80]


def test_search_rollout_depth_two_is_forwarded_and_recorded(tmp_path: Path, monkeypatch):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    _bind_temp_harness(harness, monkeypatch, registry, experiments)
    captured_cmd: list[str] = []

    def fake_run(cmd, **_kwargs):
        if cmd[:1] == ["git"]:
            raise AssertionError("git subprocess should be mocked away")
        captured_cmd[:] = list(cmd)
        json_out = Path(cmd[cmd.index("--json-out") + 1])
        depth = int(cmd[cmd.index("--search-rollout-depth") + 1])
        json_out.write_text(
            json.dumps({"score_rate": 0.5, "games": 4, "search_rollout_depth": depth}),
            encoding="utf-8",
        )
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(harness.subprocess, "run", fake_run)
    code = harness.main(["--base-seed", "20999001", "--games", "4", "--search-rollout-depth", "2"])
    assert code == 0
    assert captured_cmd[captured_cmd.index("--search-rollout-depth") + 1] == "2"
    payload = json.loads((experiments / "BENCH-root-harness-20999001.json").read_text(encoding="utf-8"))
    assert payload["cli"]["search_rollout_depth"] == 2
    assert payload["budgets"]["search_rollout_depth"] == 2
    assert "depth 2" in payload["opponent"]
    assert payload["budgets"]["candidates"] == 6
    assert payload["budgets"]["trials"] == 4
    assert payload["budgets"]["search_reply_eval"] == "max_score"
    assert payload["budgets"]["search_rollout_utility"] == "legacy"


def test_nonzero_match_exit_leaves_invoked_retired(tmp_path: Path, monkeypatch):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    _bind_temp_harness(harness, monkeypatch, registry, experiments)

    def fake_run(cmd, **_kwargs):
        assert _row_status(harness, registry, 20999001, 4) == "INVOKED_RETIRED"
        return subprocess.CompletedProcess(cmd, 3)

    monkeypatch.setattr(harness.subprocess, "run", fake_run)
    with pytest.raises(SystemExit):
        harness.main(["--base-seed", "20999001", "--games", "4"])
    assert _row_status(harness, registry, 20999001, 4) == "INVOKED_RETIRED"


def test_match_exception_leaves_invoked_retired(tmp_path: Path, monkeypatch):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    _bind_temp_harness(harness, monkeypatch, registry, experiments)

    def fake_run(cmd, **_kwargs):
        assert _row_status(harness, registry, 20999001, 4) == "INVOKED_RETIRED"
        raise RuntimeError("match process died before JSON")

    monkeypatch.setattr(harness.subprocess, "run", fake_run)
    with pytest.raises(RuntimeError, match="died before JSON"):
        harness.main(["--base-seed", "20999001", "--games", "4"])
    assert _row_status(harness, registry, 20999001, 4) == "INVOKED_RETIRED"


def test_reserved_row_overlapping_retired_m938_range_is_refused(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(
        tmp_path / "benchmark-seeds.md",
        """
## M938 bagless-playout screen reservation

M938 seeds 20298031-20298050 were invoked or reserved and are all retired.

## Root AGENTS.md harness seed lifecycle

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20298031 | 4 | 20298034 | RESERVED_NOT_INVOKED | overlaps retired M938 |
""",
    )
    err = harness.seed_block_error(
        20298031,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "20298031" in err
    assert "elsewhere" in err.lower() or "ledger" in err.lower() or "overlap" in err.lower()


def test_interruption_closure_json_range_is_refused(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(
        tmp_path / "benchmark-seeds.md",
        RESERVED_BLOCK.replace("20999001", "20298048").replace("20999004", "20298051"),
    )
    experiments = tmp_path / "experiments" / "M-938"
    experiments.mkdir(parents=True)
    (experiments / "interruption_closure.json").write_text(
        json.dumps(
            {
                "experiment_id": "M-938",
                "invoked_seeds": [20298031],
                "uninvoked_seeds_retired": [20298048, 20298049, 20298050],
                "disposition": "All 20298031-20298050 seeds retired.",
            }
        ),
        encoding="utf-8",
    )
    err = harness.seed_block_error(
        20298048,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
        overwrite=True,
    )
    assert err is not None
    assert "interruption_closure.json" in err.replace("\\", "/")
    assert "reuse" in err.lower() or "already" in err.lower()


def test_zero_byte_experiment_json_is_skipped_not_valid(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    empty = experiments / "empty_capture.json"
    empty.write_bytes(b"")
    assert empty.stat().st_size == 0
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is None


def test_malformed_experiment_json_fails_closed(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    (experiments / "broken.json").write_text("{not-json", encoding="utf-8")
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is not None
    assert "fail closed" in err.lower() or "malformed" in err.lower() or "unreadable" in err.lower()


def test_invalid_byte_experiment_json_fails_closed(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    (experiments / "invalid_bytes.json").write_bytes(b'{"invoked_seeds": [20999001]}\xff')
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is not None
    assert "fail closed" in err.lower() or "malformed" in err.lower() or "unreadable" in err.lower()


def test_utf16_bom_experiment_json_seed_overlap_is_rejected(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments" / "children" / "M-860"
    experiments.mkdir(parents=True)
    payload = json.dumps({"invoked_seeds": [20999001, 20999002]})
    (experiments / "tier1_runner.json").write_bytes(b"\xff\xfe" + payload.encode("utf-16-le"))
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "tier1_runner.json" in err.replace("\\", "/")
    assert "reuse" in err.lower() or "already" in err.lower()
    assert "fail closed" not in err.lower()


def test_powershell_literal_newline_trailer_is_parsed_and_seed_overlap_detected(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    body = json.dumps({"invoked_seeds": [20999001, 20999002]})
    (experiments / "M-409_analysis_manifest.json").write_bytes((body + "\\n").encode("utf-8"))
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is not None
    assert "M-409_analysis_manifest.json" in err.replace("\\", "/")
    assert "reuse" in err.lower() or "already" in err.lower()
    assert "fail closed" not in err.lower()


def test_object_with_other_trailing_text_fails_closed(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    body = json.dumps({"invoked_seeds": [20999001]})
    (experiments / "M-409_analysis_manifest.json").write_bytes((body + "\\n extra").encode("utf-8"))
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is not None
    assert "fail closed" in err.lower() or "malformed" in err.lower() or "unreadable" in err.lower()
    assert "already appears" not in err.lower()


def test_fresh_unique_reserved_block_is_accepted(tmp_path: Path):
    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    (experiments / "unrelated.json").write_text(
        json.dumps({"invoked_seeds": [20298031], "disposition": "All 20298031-20298050 seeds retired."}),
        encoding="utf-8",
    )
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is None


def _next_unused_official_seed_from_task() -> str:
    task_text = (REPO / "TASK.md").read_text(encoding="utf-8")
    matches = re.findall(
        r"next unused official seed\s+\*{0,2}(\d{8})\*{0,2}",
        task_text,
        flags=re.IGNORECASE,
    )
    assert matches, "TASK.md must name next unused official seed"
    unique = set(matches)
    assert len(unique) == 1, unique
    return unique.pop()


def test_lifecycle_section_does_not_name_next_fresh_seed():
    harness = _load_harness()
    next_unused_seed = _next_unused_official_seed_from_task()
    text = harness.read_registry_text(harness.SEED_REGISTRY)
    span = harness._lifecycle_section_span(text)
    assert span is not None
    section = text[span[0] : span[1]]
    assert next_unused_seed not in section
    assert "next fresh official seed" not in section.lower()


def test_never_rolls_status_back_to_reserved(tmp_path: Path, monkeypatch):

    harness = _load_harness()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    _bind_temp_harness(harness, monkeypatch, registry, experiments)

    def fake_run(cmd, **_kwargs):
        raise KeyboardInterrupt()

    monkeypatch.setattr(harness.subprocess, "run", fake_run)
    with pytest.raises(KeyboardInterrupt):
        harness.main(["--base-seed", "20999001", "--games", "4"])
    assert _row_status(harness, registry, 20999001, 4) == "INVOKED_RETIRED"
    err = harness.seed_block_error(
        20999001,
        4,
        registry_path=registry,
        experiments_dir=experiments,
        overwrite=True,
    )
    assert err is not None
    assert "RESERVED_NOT_INVOKED" not in (err or "")


def test_worktree_identity_encoding_safe_invalid_bytes_and_temp_repo(tmp_path: Path, monkeypatch):
    harness = _load_harness()
    invalid_status = b" M caf\xe9.bin\n"  # CP1252 é; invalid UTF-8 as a 1-byte sequence
    invalid_diff = b"diff --git a/caf\xe9.bin b/caf\xe9.bin\n+\xff\xfe\n"
    real_run = subprocess.run

    def fake_git(cmd, **kwargs):
        assert kwargs.get("text") is False
        if "rev-parse" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=b"abc123def\n", stderr=b"")
        if "status" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=invalid_status, stderr=b"")
        if "diff" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=invalid_diff, stderr=b"")
        raise AssertionError(cmd)

    monkeypatch.setattr(harness.subprocess, "run", fake_git)
    dirty = harness.worktree_identity(tmp_path)
    assert dirty["git_revision"] == "abc123def"
    assert dirty["dirty"] is True
    assert "caf\\xe9.bin" in dirty["status_porcelain"]
    assert dirty["patch_sha256"] == hashlib.sha256(invalid_status + b"\n" + invalid_diff).hexdigest()

    def fake_git_clean(cmd, **kwargs):
        assert kwargs.get("text") is False
        if "rev-parse" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=b"abc123def\n", stderr=b"")
        if "status" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=b"", stderr=b"")
        if "diff" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=b"", stderr=b"")
        raise AssertionError(cmd)

    monkeypatch.setattr(harness.subprocess, "run", fake_git_clean)
    clean = harness.worktree_identity(tmp_path)
    assert clean["dirty"] is False
    assert clean["patch_sha256"] != dirty["patch_sha256"]
    assert clean["patch_sha256"] == hashlib.sha256(b"\n").hexdigest()
    monkeypatch.setattr(harness.subprocess, "run", real_run)

    repo = tmp_path / "wt"
    repo.mkdir()
    real_run(["git", "init"], cwd=repo, check=True, capture_output=True)
    real_run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True, capture_output=True)
    real_run(["git", "config", "user.name", "test"], cwd=repo, check=True, capture_output=True)
    (repo / "tracked.txt").write_text("clean\n", encoding="ascii")
    real_run(["git", "add", "tracked.txt"], cwd=repo, check=True, capture_output=True)
    real_run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)
    before = harness.worktree_identity(repo)
    assert before["git_revision"]
    (repo / "tracked.txt").write_bytes(b"dirty \xff CP1252 \x80\n")
    after = harness.worktree_identity(repo)
    assert after["dirty"] is True
    assert after["patch_sha256"] != before["patch_sha256"]
