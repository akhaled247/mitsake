"""Synthetic tests for M-996 paired panel wrapper (no games, helpers, or panels)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m996_paired_panel.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("m996_paired_panel", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _valid_panel_argv(tmp_path: Path) -> list[str]:
    return [
        "--json-out",
        str(tmp_path / "panel.json"),
        "--turn-jsonl-out",
        str(tmp_path / "turns.jsonl"),
        "--include-search-public-views-in-turns",
        "--include-search-rack-in-turns",
        "--games",
        "2",
    ]


def test_requires_json_out_and_turn_jsonl(tmp_path: Path):
    m996 = _load_module()
    base = [
        "--turn-jsonl-out",
        str(tmp_path / "turns.jsonl"),
        "--include-search-public-views-in-turns",
        "--include-search-rack-in-turns",
    ]
    with pytest.raises(m996.M996IntegrityError, match="--json-out"):
        m996.validate_m996_turn_telemetry_argv(base)

    with pytest.raises(m996.M996IntegrityError, match="turn-jsonl-out"):
        m996.validate_m996_turn_telemetry_argv(
            [
                "--json-out",
                str(tmp_path / "panel.json"),
                "--include-search-public-views-in-turns",
                "--include-search-rack-in-turns",
            ]
        )


def test_requires_search_public_views_and_search_rack_flags(tmp_path: Path):
    m996 = _load_module()
    panel_json = str(tmp_path / "panel.json")
    turns = str(tmp_path / "turns.jsonl")
    with pytest.raises(m996.M996IntegrityError, match="public-views"):
        m996.validate_m996_turn_telemetry_argv(
            [
                "--json-out",
                panel_json,
                "--turn-jsonl-out",
                turns,
                "--include-search-rack-in-turns",
            ]
        )
    with pytest.raises(m996.M996IntegrityError, match="search-rack"):
        m996.validate_m996_turn_telemetry_argv(
            [
                "--json-out",
                panel_json,
                "--turn-jsonl-out",
                turns,
                "--include-search-public-views-in-turns",
            ]
        )


def test_rejects_macondo_rack_capture_flag(tmp_path: Path):
    m996 = _load_module()
    with pytest.raises(m996.M996IntegrityError, match="macondo-rack"):
        m996.validate_m996_turn_telemetry_argv(
            [
                "--json-out",
                str(tmp_path / "panel.json"),
                "--turn-jsonl-out",
                str(tmp_path / "turns.jsonl"),
                "--include-search-public-views-in-turns",
                "--include-search-rack-in-turns",
                "--include-macondo-rack-in-turns",
            ]
        )


def test_rejects_duplicate_json_and_turn_output_paths(tmp_path: Path):
    m996 = _load_module()
    same = tmp_path / "combined.jsonl"
    with pytest.raises(m996.M996IntegrityError, match="must differ"):
        m996.validate_m996_turn_telemetry_argv(
            [
                "--json-out",
                str(same),
                "--turn-jsonl-out",
                str(same),
                "--include-search-public-views-in-turns",
                "--include-search-rack-in-turns",
            ]
        )


def test_reference_hash_mismatch_refused(tmp_path: Path):
    m996 = _load_module()
    ref_dir = tmp_path / "mitsake" / "scripts"
    ref_dir.mkdir(parents=True)
    (ref_dir / "m962_outcome_blind_panel.py").write_text("# stale reference\n", encoding="utf-8")
    with pytest.raises(m996.M996IntegrityError, match="frozen reference wrapper sha256"):
        m996.load_frozen_reference_module(tmp_path)


def test_reference_hash_checked_before_import(tmp_path: Path, monkeypatch):
    m996 = _load_module()
    ref_dir = tmp_path / "mitsake" / "scripts"
    ref_dir.mkdir(parents=True)
    ref_file = ref_dir / "m962_outcome_blind_panel.py"
    ref_file.write_text("VALUE = 1\n", encoding="utf-8")

    def _boom(*_args, **_kwargs):
        raise AssertionError("import must not run when hash mismatches")

    monkeypatch.setattr(m996.importlib.util, "spec_from_file_location", _boom)
    with pytest.raises(m996.M996IntegrityError, match="sha256"):
        m996.load_frozen_reference_module(tmp_path)


def test_load_succeeds_when_reference_hash_matches(tmp_path: Path, monkeypatch):
    m996 = _load_module()
    ref_dir = tmp_path / "mitsake" / "scripts"
    ref_dir.mkdir(parents=True)
    ref_file = ref_dir / "m962_outcome_blind_panel.py"
    ref_file.write_text("REQUIRED_HEAD = 'cf6cd80f7ba9545256b1a399a4bfde6c51121958'\n", encoding="utf-8")
    monkeypatch.setattr(m996, "sha256_file", lambda _path: m996.FROZEN_REFERENCE_SHA256)
    module, path, digest = m996.load_frozen_reference_module(tmp_path)
    assert path == ref_file.resolve()
    assert digest == m996.FROZEN_REFERENCE_SHA256
    assert module.REQUIRED_HEAD == m996.REQUIRED_HEAD


def test_main_delegates_to_frozen_reference_without_ex043(tmp_path: Path, monkeypatch):
    m996 = _load_module()
    worktree = tmp_path / "wt"
    worktree.mkdir()
    panel_argv = _valid_panel_argv(tmp_path)
    argv = ["--isolated-worktree", str(worktree), *panel_argv]

    calls = {"frozen_main": 0, "ex043": 0}

    class FakeRef(ModuleType):
        M962IntegrityError = type("M962IntegrityError", (RuntimeError,), {})

        def __init__(self) -> None:
            super().__init__("fake_ref")
            self.parse_wrapper_argv = lambda _a: (worktree, panel_argv)
            self.attach_provenance_to_json = lambda *_a, **_k: None

        def main(self, incoming):
            calls["frozen_main"] += 1
            assert list(incoming) == argv
            return 0

    fake = FakeRef()
    monkeypatch.setattr(
        m996,
        "load_frozen_reference_module",
        lambda _wt: (fake, Path("ref.py"), m996.FROZEN_REFERENCE_SHA256),
    )

    def _ex043_should_not_run(*_a, **_k):
        calls["ex043"] += 1
        raise AssertionError("ex043_macondo_panel must not be imported")

    monkeypatch.setattr(m996.importlib, "import_module", _ex043_should_not_run)
    assert m996.main(argv) == 0
    assert calls == {"frozen_main": 1, "ex043": 0}


def _frozen_base_attach():
    def attach(path, prov):
        path.write_text(
            json.dumps({"games": 0, "m962_provenance": dict(prov)}),
            encoding="utf-8",
        )

    return attach


def test_attach_m996_provenance_adds_telemetry_record(tmp_path: Path):
    m996 = _load_module()
    json_out = tmp_path / "panel.json"
    turn_path = tmp_path / "turns.jsonl"
    json_out.write_text(json.dumps({"games": 0}), encoding="utf-8")

    base_attach = _frozen_base_attach()
    base = {"wrapper_path": "/other/wrapper.py", "native_extension": {"sha256": "abc"}}
    m996.attach_m996_provenance_to_json(
        json_out,
        base,
        attach_provenance_to_json=base_attach,
        panel_integrity_error=RuntimeError,
        reference_wrapper_path=tmp_path / "ref.py",
        reference_wrapper_sha256=m996.FROZEN_REFERENCE_SHA256,
        turn_telemetry_jsonl=turn_path,
    )
    payload = json.loads(json_out.read_text(encoding="utf-8"))
    m996_prov = payload["m996_provenance"]
    assert m996_prov["reference_wrapper_sha256"] == m996.FROZEN_REFERENCE_SHA256
    assert m996_prov["turn_telemetry_jsonl"] == str(turn_path.resolve())
    assert m996_prov["include_search_public_views_in_turns"] is True
    assert m996_prov["include_search_rack_in_turns"] is True
    assert m996_prov["include_macondo_rack_in_turns"] is False
    assert m996_prov["wrapper_sha256"] == m996.sha256_file(m996.WRAPPER_PATH)
    assert payload["m962_provenance"]["native_extension"]["sha256"] == "abc"


def test_main_patched_attach_calls_frozen_once_no_recursion(tmp_path: Path, monkeypatch):
    m996 = _load_module()
    worktree = tmp_path / "wt"
    worktree.mkdir()
    panel_argv = _valid_panel_argv(tmp_path)
    argv = ["--isolated-worktree", str(worktree), *panel_argv]
    json_out = tmp_path / "panel.json"
    turn_path = tmp_path / "turns.jsonl"
    base_prov = {"wrapper_path": "/frozen/wrapper.py", "native_extension": {"sha256": "deadbeef"}}

    base_attach_calls: list[tuple[Path, dict]] = []
    patched_attach_calls = 0
    max_depth = [0]
    depth = [0]

    def frozen_attach(path, prov):
        depth[0] += 1
        max_depth[0] = max(max_depth[0], depth[0])
        try:
            base_attach_calls.append((path, dict(prov)))
            path.write_text(
                json.dumps({"games": 0, "m962_provenance": dict(prov)}),
                encoding="utf-8",
            )
        finally:
            depth[0] -= 1

    class FakeRef(ModuleType):
        M962IntegrityError = type("M962IntegrityError", (RuntimeError,), {})

        def __init__(self) -> None:
            super().__init__("fake_ref")
            self.parse_wrapper_argv = lambda _a: (worktree, panel_argv)
            self.attach_provenance_to_json = frozen_attach

        def main(self, incoming):
            assert list(incoming) == argv
            nonlocal patched_attach_calls
            patched_attach_calls += 1
            self.attach_provenance_to_json(json_out, base_prov)
            return 0

    fake = FakeRef()
    monkeypatch.setattr(
        m996,
        "load_frozen_reference_module",
        lambda _wt: (fake, tmp_path / "ref.py", m996.FROZEN_REFERENCE_SHA256),
    )
    assert m996.main(argv) == 0
    assert patched_attach_calls == 1
    assert len(base_attach_calls) == 1
    assert base_attach_calls[0][0] == json_out
    assert max_depth[0] == 1
    payload = json.loads(json_out.read_text(encoding="utf-8"))
    assert payload["m962_provenance"]["native_extension"]["sha256"] == "deadbeef"
    m996_prov = payload["m996_provenance"]
    assert m996_prov["turn_telemetry_jsonl"] == str(turn_path.resolve())
    assert m996_prov["m962_panel_provenance"]["native_extension"]["sha256"] == "deadbeef"