"""Guards for the paired baseline-vs-candidate engine pre-screen (no live match)."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import math
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
MODULE_PATH = REPO / "benchmarks" / "paired_engine_benchmark.py"

RESERVED_BLOCK = """
## Root AGENTS.md harness seed lifecycle

Exact `base_seed` and `games` must be listed below with status `RESERVED_NOT_INVOKED`
before a paired pre-screen may launch. Both arms share this one block. `--overwrite` never reuses seeds.

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20999201 | 40 | 20999240 | RESERVED_NOT_INVOKED | paired test reservation |
"""

CONSUMED_FOUR = """
## Root AGENTS.md harness seed lifecycle

| base_seed | games | last_seed | status | notes |
| --- | --- | --- | --- | --- |
| 20298311 | 4 | 20298314 | CONSUMED | first baseline; never reuse |
"""


def _load_mod():
    spec = importlib.util.spec_from_file_location("paired_engine_benchmark", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_registry(path: Path, body: str) -> Path:
    path.write_bytes(body.encode("utf-8"))
    return path


def _row_status(mod, registry: Path, base_seed: int, games: int) -> str | None:
    rows = mod.root.parse_lifecycle_rows(mod.root.read_registry_text(registry))
    match = next((row for row in rows if row["base_seed"] == base_seed and row["games"] == games), None)
    return None if match is None else match["status"]


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _make_bundle(path: Path, files: dict[str, bytes], *, zip_sha_wrong: bool = False) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    buffer = io.BytesIO()
    file_meta = {}
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            zf.writestr(name, data)
            file_meta[name] = {"sha256": _sha256_bytes(data), "size_bytes": len(data)}
    raw = buffer.getvalue()
    path.write_bytes(raw)
    zip_sha = _sha256_bytes(raw)
    if zip_sha_wrong:
        zip_sha = "0" * 64
    native_name = next((n for n in files if n.endswith(".pyd") or n.endswith(".so")), "")
    native_abi = ""
    if native_name:
        stem = Path(native_name).name
        if stem.endswith(".pyd"):
            stem = stem[: -len(".pyd")]
        elif stem.endswith(".so"):
            stem = stem[: -len(".so")]
        native_abi = stem.split(".", 1)[1] if "." in stem else stem
    manifest = {
        "bundle_zip_path": str(path),
        "bundle_zip_sha256": zip_sha,
        "identity_confidence": "test bundle",
        "exact_four_game_arm_claimed": False,
        "files": file_meta,
        "native": {
            "extension_arcname": native_name,
            "sha256": file_meta.get(native_name, {}).get("sha256"),
            "abi": native_abi,
            "platform": native_abi,
            "soabi": native_abi,
        },
        "lexicon": {"copied_into_bundle": False, "identifier": "nwl23"},
        "excluded": ["venv", "lexicon contents"],
    }
    sidecar = path.with_suffix(".manifest.json")
    sidecar.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return path


DEFAULT_NATIVE = "scrabble_native/scrabble_native.cp313-win_amd64.pyd"
LINUX_NATIVE = "scrabble_native/scrabble_native.cpython-313-x86_64-linux-gnu.so"


def _engine_files(
    native: bytes = b"pyd",
    *,
    native_name: str = DEFAULT_NATIVE,
    extra: dict[str, bytes] | None = None,
    python_overrides: dict[str, bytes] | None = None,
) -> dict[str, bytes]:
    files = {
        "scrabble_engine/__init__.py": b"# engine",
        "scrabble_engine/game.py": b"# game",
        "scrabble_engine/agents.py": b"# agents",
        "scrabble_engine/match_eval.py": b"# match_eval",
        "scrabble_native/__init__.py": b"# native init",
        native_name: native,
        "MANIFEST.json": b"{}",
    }
    if python_overrides:
        files.update(python_overrides)
    if extra:
        files.update(extra)
    return files


def _game_row(index: int, base_seed: int, *, outcome: float, spread: int, wall: float, **extra) -> dict:
    seed = base_seed + index
    row = {
        "index": index,
        "seed": seed,
        "pairing_key": seed,
        "agent_a_starts": index % 2 == 0,
        "outcome_a": outcome,
        "spread_a": spread,
        "wall_seconds": wall,
        "truncated": False,
        "end_reason": "playout",
        "completed": True,
    }
    row.update(extra)
    return row


def _panel(base_seed: int, games: int, rows: list[dict], **overrides) -> dict:
    panel = {
        "games": games,
        "scheduled_games": games,
        "score_rate": sum(r["outcome_a"] for r in rows) / games,
        "mean_spread": sum(r["spread_a"] for r in rows) / games,
        "agent_a": "search",
        "agent_b": "heuristic",
        "endgame_mode": "wespa_double",
        "lexicon": "nwl23",
        "candidates": 6,
        "trials": 4,
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_rollout_depth": 1,
        "search_backend": "rust",
        "movegen_backend": "native",
        "truncated_games": 0,
        "truncated": 0,
        "games_detail": rows,
        "total_wall_seconds": sum(r["wall_seconds"] for r in rows),
        "seed": base_seed,
    }
    panel.update(overrides)
    return panel


def _movegen(rate: float) -> dict:
    return {
        "legal_plays_per_sec": rate,
        "timed_wall_seconds": 0.2,
        "warmup_reps": 3,
        "timed_reps": 20,
        "legal_play_count": 10,
        "generator": "generate_plays_max_score",
        "native_movegen": True,
        "engine_mode": "rust",
        "loaded_scrabble_engine": "extract/scrabble_engine/__init__.py",
        "loaded_scrabble_native": "extract/scrabble_native/__init__.py",
    }


def _bind(mod, monkeypatch, registry: Path, experiments: Path, lexicon: Path, opening: Path) -> None:
    experiments.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(mod, "running_under_mitsake_venv", lambda: True)
    monkeypatch.setattr(mod.root, "running_under_mitsake_venv", lambda: True)
    monkeypatch.setattr(mod.root, "SEED_REGISTRY", registry)
    monkeypatch.setattr(mod.root, "EXPERIMENTS_DIR", experiments)
    monkeypatch.setattr(mod, "SEED_REGISTRY", registry)
    monkeypatch.setattr(mod, "EXPERIMENTS_DIR", experiments)
    monkeypatch.setattr(mod.root, "venv_python", lambda: Path(sys.executable))
    monkeypatch.setattr(mod, "venv_python", lambda: Path(sys.executable))
    monkeypatch.setattr(mod, "LEXICON_NWL23", lexicon)
    monkeypatch.setattr(mod, "OPENING_PATH", opening)
    monkeypatch.setattr(
        mod.root,
        "worktree_identity",
        lambda _repo: {
            "git_revision": "testrev",
            "dirty": True,
            "status_porcelain": " M x",
            "patch_sha256": "patch",
        },
    )


def test_missing_required_cli_fails(monkeypatch):
    mod = _load_mod()
    monkeypatch.setattr(mod, "running_under_mitsake_venv", lambda: True)
    with pytest.raises(SystemExit):
        mod.main([])
    with pytest.raises(SystemExit):
        mod.main(["--baseline-bundle", "a.zip", "--candidate-bundle", "b.zip", "--base-seed", "20999201"])
    with pytest.raises(SystemExit):
        mod.main(
            [
                "--baseline-bundle",
                "a.zip",
                "--candidate-bundle",
                "b.zip",
                "--games",
                "40",
            ]
        )


def test_games_below_40_refused(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    _bind(mod, monkeypatch, registry, tmp_path / "experiments", lexicon, opening)
    with pytest.raises(SystemExit, match="at least 40"):
        mod.main(
            [
                "--baseline-bundle",
                str(baseline),
                "--candidate-bundle",
                str(candidate),
                "--base-seed",
                "20999201",
                "--games",
                "4",
                "--lexicon",
                str(lexicon),
                "--opening",
                str(opening),
            ]
        )
    assert _row_status(mod, registry, 20999201, 40) == "RESERVED_NOT_INVOKED"


def test_consumed_20298311_block_never_reused(tmp_path: Path):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", CONSUMED_FOUR)
    err = mod.root.seed_block_error(
        20298311,
        4,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
        overwrite=True,
    )
    assert err is not None
    assert "consumed" in err.lower() or "forbidden" in err.lower() or "reuse" in err.lower()


def test_zero_byte_experiment_json_is_skipped_not_valid(tmp_path: Path):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    empty = experiments / "empty_capture.json"
    empty.write_bytes(b"")
    assert empty.stat().st_size == 0
    err = mod.root.seed_block_error(
        20999201,
        40,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is None


def test_utf16_bom_experiment_json_seed_overlap_is_rejected(tmp_path: Path):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments" / "children" / "M-860"
    experiments.mkdir(parents=True)
    payload = json.dumps({"invoked_seeds": [20999201, 20999202]})
    (experiments / "tier1_runner.json").write_bytes(b"\xff\xfe" + payload.encode("utf-16-le"))
    err = mod.root.seed_block_error(
        20999201,
        40,
        registry_path=registry,
        experiments_dir=tmp_path / "experiments",
    )
    assert err is not None
    assert "tier1_runner.json" in err.replace("\\", "/")
    assert "reuse" in err.lower() or "already" in err.lower()
    assert "fail closed" not in err.lower()


def test_malformed_and_invalid_byte_experiment_json_fail_closed(tmp_path: Path):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    malformed = tmp_path / "experiments" / "malformed"
    malformed.mkdir(parents=True)
    (malformed / "broken.json").write_text("{not-json", encoding="utf-8")
    err = mod.root.seed_block_error(
        20999201,
        40,
        registry_path=registry,
        experiments_dir=malformed,
    )
    assert err is not None
    assert "fail closed" in err.lower() or "malformed" in err.lower() or "unreadable" in err.lower()

    invalid = tmp_path / "experiments" / "invalid"
    invalid.mkdir(parents=True)
    (invalid / "invalid_bytes.json").write_bytes(b'{"invoked_seeds": [20999201]}\xff')
    err = mod.root.seed_block_error(
        20999201,
        40,
        registry_path=registry,
        experiments_dir=invalid,
    )
    assert err is not None
    assert "fail closed" in err.lower() or "malformed" in err.lower() or "unreadable" in err.lower()


def test_powershell_literal_newline_trailer_is_parsed_and_seed_overlap_detected(tmp_path: Path):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    body = json.dumps({"invoked_seeds": [20999201, 20999202]})
    (experiments / "M-410_implementation_freeze.json").write_bytes((body + "\\n").encode("utf-8"))
    err = mod.root.seed_block_error(
        20999201,
        40,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is not None
    assert "M-410_implementation_freeze.json" in err.replace("\\", "/")
    assert "reuse" in err.lower() or "already" in err.lower()
    assert "fail closed" not in err.lower()


def test_object_with_other_trailing_text_fails_closed(tmp_path: Path):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    experiments = tmp_path / "experiments"
    experiments.mkdir()
    body = json.dumps({"invoked_seeds": [20999201]})
    (experiments / "M-410_implementation_freeze.json").write_bytes((body + "\\n extra").encode("utf-8"))
    err = mod.root.seed_block_error(
        20999201,
        40,
        registry_path=registry,
        experiments_dir=experiments,
    )
    assert err is not None
    assert "fail closed" in err.lower() or "malformed" in err.lower() or "unreadable" in err.lower()
    assert "already appears" not in err.lower()


def test_bundle_sha256_mismatch_fails(tmp_path: Path):
    mod = _load_mod()
    path = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"), zip_sha_wrong=True)
    with pytest.raises(SystemExit, match="sha256"):
        mod.validate_engine_bundle(path)


def test_bundle_file_hash_mismatch_fails(tmp_path: Path):
    mod = _load_mod()
    path = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    sidecar = json.loads(path.with_suffix(".manifest.json").read_text(encoding="utf-8"))
    sidecar["files"]["scrabble_engine/__init__.py"]["sha256"] = "ab" * 32
    path.with_suffix(".manifest.json").write_text(json.dumps(sidecar), encoding="utf-8")
    with pytest.raises(SystemExit, match="sha256"):
        mod.validate_engine_bundle(path)


def test_zip_slip_is_refused(tmp_path: Path):
    mod = _load_mod()
    path = tmp_path / "evil.zip"
    files = _engine_files(b"e")
    files["../evil.py"] = b"nope"
    buffer = io.BytesIO()
    file_meta = {}
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)
            file_meta[name] = {"sha256": _sha256_bytes(data), "size_bytes": len(data)}
    raw = buffer.getvalue()
    path.write_bytes(raw)
    manifest = {
        "bundle_zip_sha256": _sha256_bytes(raw),
        "files": file_meta,
        "identity_confidence": "evil",
        "exact_four_game_arm_claimed": False,
    }
    path.with_suffix(".manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(SystemExit, match="unsafe|zip slip|illegal"):
        dest = tmp_path / "extract"
        dest.mkdir()
        mod.validate_engine_bundle(path)
        mod.safe_extract_bundle(path, dest)


def test_valid_bundle_extracts_and_records_hashes(tmp_path: Path):
    mod = _load_mod()
    path = _make_bundle(tmp_path / "base.zip", _engine_files(b"ok"))
    info = mod.validate_engine_bundle(path)
    dest = tmp_path / "extract"
    dest.mkdir()
    extracted = mod.safe_extract_bundle(path, dest)
    assert (extracted / "scrabble_engine" / "__init__.py").is_file()
    assert (extracted / "scrabble_native" / "__init__.py").is_file()
    assert info["bundle_zip_sha256"] == _sha256_bytes(path.read_bytes())
    assert info["native_sha256"]


def test_same_seed_pairing_and_ci_math():
    mod = _load_mod()
    base_seed = 20999201
    games = 40
    baseline_rows = [
        _game_row(i, base_seed, outcome=0.0, spread=0, wall=2.0) for i in range(games)
    ]
    candidate_rows = [
        _game_row(i, base_seed, outcome=1.0, spread=10, wall=1.0) for i in range(games)
    ]
    paired = mod.pair_and_summarize(
        _panel(base_seed, games, baseline_rows),
        _panel(base_seed, games, candidate_rows),
        base_seed=base_seed,
        games=games,
    )
    assert paired["n_pairs"] == 40
    assert paired["paired_rows"][0]["seed"] == base_seed
    assert paired["paired_rows"][0]["pairing_key"] == base_seed
    assert paired["outcome_delta"]["mean"] == pytest.approx(1.0)
    assert paired["spread_delta"]["mean"] == pytest.approx(10.0)
    assert paired["wall_delta"]["mean"] == pytest.approx(-1.0)
    assert paired["wall_ratio"]["geometric_mean"] == pytest.approx(0.5)
    assert paired["ci_method"] == mod.CI_METHOD
    lo, hi = paired["outcome_delta"]["ci95"]
    assert lo == pytest.approx(1.0)
    assert hi == pytest.approx(1.0)
    tcrit = mod.student_t_ppf(0.975, 39)
    assert tcrit == pytest.approx(2.0227, rel=1e-3)


def test_missing_or_malformed_game_rows_fail():
    mod = _load_mod()
    base_seed = 20999201
    games = 40
    good = [_game_row(i, base_seed, outcome=0.5, spread=1, wall=1.0) for i in range(games)]
    missing_key = [dict(row) for row in good]
    del missing_key[3]["pairing_key"]
    with pytest.raises(SystemExit, match="pairing_key"):
        mod.validate_arm_games(_panel(base_seed, games, missing_key), base_seed=base_seed, games=games)

    truncated = [dict(row) for row in good]
    truncated[2]["truncated"] = True
    truncated[2]["completed"] = False
    with pytest.raises(SystemExit, match="completed"):
        mod.validate_arm_games(_panel(base_seed, games, truncated), base_seed=base_seed, games=games)

    bad_starter = [dict(row) for row in good]
    bad_starter[1]["agent_a_starts"] = True
    with pytest.raises(SystemExit, match="starter"):
        mod.validate_arm_games(_panel(base_seed, games, bad_starter), base_seed=base_seed, games=games)

    bad_seed = [dict(row) for row in good]
    bad_seed[5]["seed"] = 1
    with pytest.raises(SystemExit, match="seed"):
        mod.validate_arm_games(_panel(base_seed, games, bad_seed), base_seed=base_seed, games=games)

    panel_missing_wall = _panel(base_seed, games, [dict(row) for row in good])
    panel_missing_wall["games_detail"][0].pop("wall_seconds")
    with pytest.raises(SystemExit, match="wall"):
        mod.validate_arm_games(panel_missing_wall, base_seed=base_seed, games=games)


def test_mismatched_pairing_keys_fail():
    mod = _load_mod()
    base_seed = 20999201
    games = 40
    baseline = [_game_row(i, base_seed, outcome=0.0, spread=0, wall=1.0) for i in range(games)]
    candidate = [_game_row(i, base_seed, outcome=1.0, spread=1, wall=1.0) for i in range(games)]
    candidate[0]["pairing_key"] = candidate[1]["pairing_key"]
    with pytest.raises(SystemExit, match="pair|pairing_key"):
        mod.pair_and_summarize(
            _panel(base_seed, games, baseline),
            _panel(base_seed, games, candidate),
            base_seed=base_seed,
            games=games,
        )


def test_missing_movegen_metric_is_not_substituted():
    mod = _load_mod()
    with pytest.raises(SystemExit, match="moves/sec|legal_plays"):
        mod.require_movegen_metrics({"legal_plays_per_sec": None})
    with pytest.raises(SystemExit, match="moves/sec|legal_plays"):
        mod.require_movegen_metrics({})
    with pytest.raises(SystemExit, match="ratio"):
        mod.movegen_ratio(10.0, 0.0)


def _snapshot_tree(tmp_path: Path, *, lexicon_py: bool = False, rust: bool = False) -> tuple[Path, Path]:
    engine_root = tmp_path / "mitsake"
    (engine_root / "scrabble_engine").mkdir(parents=True)
    (engine_root / "scrabble_engine" / "__init__.py").write_text("x", encoding="utf-8")
    if lexicon_py:
        (engine_root / "scrabble_engine" / "lexicon.py").write_text("# lexicon loader\n", encoding="utf-8")
    (engine_root / "lexicons").mkdir()
    (engine_root / "lexicons" / "nwl23.txt").write_text("AA\n", encoding="utf-8")
    native = tmp_path / "site" / "scrabble_native"
    native.mkdir(parents=True)
    (native / "__init__.py").write_text("n", encoding="utf-8")
    (native / "scrabble_native.cp313-win_amd64.pyd").write_bytes(b"pyd")
    venv = engine_root / ".venv" / "Lib"
    venv.mkdir(parents=True)
    (venv / "secret.py").write_text("no", encoding="utf-8")
    if rust:
        src = engine_root / "scrabble_native" / "src"
        src.mkdir(parents=True)
        (src / "lib.rs").write_text("fn lib() {}\n", encoding="utf-8")
        (src / "search.rs").write_text("fn search() {}\n", encoding="utf-8")
        (engine_root / "scrabble_native" / "Cargo.toml").write_text("[package]\nname='n'\n", encoding="utf-8")
        (engine_root / "scrabble_native" / "Cargo.lock").write_text("# lock\n", encoding="utf-8")
        (engine_root / "pyproject.toml").write_text("[build-system]\nrequires=['maturin']\n", encoding="utf-8")
    return engine_root, native


def _attach_native_source(mod, bundle: Path, records: list[dict]) -> None:
    sidecar = bundle.with_suffix(".manifest.json")
    payload = json.loads(sidecar.read_text(encoding="utf-8"))
    payload["native_source_inputs"] = records
    payload["native_source_tree_digest"] = mod.native_source_tree_digest(records)
    sidecar.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def test_snapshot_refuses_overwrite_and_skips_lexicon_venv(tmp_path: Path):
    mod = _load_mod()
    engine_root, native = _snapshot_tree(tmp_path, lexicon_py=True)
    out = tmp_path / "cand.zip"
    manifest_path, info = mod.snapshot_current_engine_bundle(
        out,
        engine_root=engine_root,
        native_package_dir=native,
        overwrite=False,
    )
    assert out.is_file()
    assert manifest_path.is_file()
    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
    assert "scrabble_engine/__init__.py" in names
    assert "scrabble_engine/lexicon.py" in names
    assert "scrabble_native/__init__.py" in names
    assert not any("nwl23" in n.lower() for n in names)
    assert not any(".venv" in n or "lexicons/" in n for n in names)
    sidecar = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert sidecar["bundle_zip_sha256"] == _sha256_bytes(out.read_bytes())
    assert sidecar["files"]["scrabble_engine/__init__.py"]["sha256"]
    assert sidecar["files"]["scrabble_engine/lexicon.py"]["sha256"]
    assert sidecar["lexicon"]["copied_into_bundle"] is False
    with pytest.raises(SystemExit, match="overwrite"):
        mod.snapshot_current_engine_bundle(
            out,
            engine_root=engine_root,
            native_package_dir=native,
            overwrite=False,
        )


def test_snapshot_allows_lexicon_py_rejects_lexicons_data_and_venv(tmp_path: Path):
    mod = _load_mod()
    engine_root, native = _snapshot_tree(tmp_path, lexicon_py=True)
    out = tmp_path / "ok.zip"
    _, info = mod.snapshot_current_engine_bundle(
        out,
        engine_root=engine_root,
        native_package_dir=native,
        overwrite=False,
    )
    with zipfile.ZipFile(out) as zf:
        names = zf.namelist()
    assert "scrabble_engine/lexicon.py" in names
    assert not any(n.replace("\\", "/").split("/")[0] == "lexicons" or "/lexicons/" in n.replace("\\", "/") for n in names)

    lex_data_root, lex_native = _snapshot_tree(tmp_path / "lexdata", lexicon_py=True)
    (lex_data_root / "scrabble_engine" / "lexicons").mkdir()
    (lex_data_root / "scrabble_engine" / "lexicons" / "nwl23.txt").write_text("AA\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="lexicon data"):
        mod.snapshot_current_engine_bundle(
            tmp_path / "lexdata.zip",
            engine_root=lex_data_root,
            native_package_dir=lex_native,
            overwrite=False,
        )

    venv_root, venv_native = _snapshot_tree(tmp_path / "venvpkg", lexicon_py=True)
    nested = venv_root / "scrabble_engine" / ".venv"
    nested.mkdir()
    (nested / "secret.py").write_text("no", encoding="utf-8")
    with pytest.raises(SystemExit, match="venv"):
        mod.snapshot_current_engine_bundle(
            tmp_path / "venv.zip",
            engine_root=venv_root,
            native_package_dir=venv_native,
            overwrite=False,
        )


def test_snapshot_records_native_source_hashes_without_copying(tmp_path: Path):
    mod = _load_mod()
    engine_root, native = _snapshot_tree(tmp_path, lexicon_py=True, rust=True)
    out = tmp_path / "src.zip"
    sidecar_path, _info = mod.snapshot_current_engine_bundle(
        out,
        engine_root=engine_root,
        native_package_dir=native,
        overwrite=False,
    )
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    expected = mod.collect_native_source_inputs(engine_root)
    by_path = {item["path"]: item for item in sidecar["native_source_inputs"]}
    assert sidecar["native_source_copied_into_bundle"] is False
    assert sidecar["native_source_tree_digest"] == mod.native_source_tree_digest(expected)
    assert set(by_path) == {
        "scrabble_native/src/lib.rs",
        "scrabble_native/src/search.rs",
        "scrabble_native/Cargo.toml",
        "scrabble_native/Cargo.lock",
        "pyproject.toml",
    }
    assert "scrabble_native/build.rs" not in by_path
    for item in expected:
        got = by_path[item["path"]]
        data = (engine_root / item["path"]).read_bytes()
        assert got["sha256"] == _sha256_bytes(data)
        assert got["size"] == len(data)
        assert got["mtime_ns"] == item["mtime_ns"]
        assert isinstance(got["mtime_ns"], int)
    with zipfile.ZipFile(out) as zf:
        names = [n.replace("\\", "/") for n in zf.namelist()]
    assert not any(n.endswith(".rs") or n.endswith("Cargo.toml") or n.endswith("pyproject.toml") for n in names)
    validated = mod.validate_engine_bundle(out)
    assert validated["source_attribution"] == "recorded"
    assert validated["native_source_tree_digest"] == sidecar["native_source_tree_digest"]
    assert validated["native_source_inputs"] == sidecar["native_source_inputs"]


def test_native_source_delta_reports_changed_inputs(tmp_path: Path):
    mod = _load_mod()
    lib_a = _sha256_bytes(b"fn a() {}")
    lib_b = _sha256_bytes(b"fn b() {}")
    cargo = _sha256_bytes(b"[package]\n")
    pyproject = _sha256_bytes(b"[build-system]\n")
    base_records = [
        {"path": "scrabble_native/src/lib.rs", "sha256": lib_a, "size": 10, "mtime_ns": 1},
        {"path": "scrabble_native/Cargo.toml", "sha256": cargo, "size": 11, "mtime_ns": 2},
        {"path": "pyproject.toml", "sha256": pyproject, "size": 12, "mtime_ns": 3},
    ]
    cand_records = [
        {"path": "scrabble_native/src/lib.rs", "sha256": lib_b, "size": 10, "mtime_ns": 4},
        {"path": "scrabble_native/src/search.rs", "sha256": _sha256_bytes(b"fn s() {}"), "size": 9, "mtime_ns": 5},
        {"path": "scrabble_native/Cargo.toml", "sha256": cargo, "size": 11, "mtime_ns": 2},
        {"path": "pyproject.toml", "sha256": pyproject, "size": 12, "mtime_ns": 3},
    ]
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native-a"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"native-b"))
    _attach_native_source(mod, baseline, base_records)
    _attach_native_source(mod, candidate, cand_records)
    result = mod.require_native_only_bundle_delta(
        mod.validate_engine_bundle(baseline),
        mod.validate_engine_bundle(candidate),
    )
    assert result["source_attribution"] == "recorded"
    assert result["changed_source_inputs"] == [
        "scrabble_native/src/lib.rs",
        "scrabble_native/src/search.rs",
    ]
    assert result["native_bytes_differ"] is True


def test_old_sidecars_source_attribution_unproven(tmp_path: Path):
    mod = _load_mod()
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native-a"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"native-b"))
    base_info = mod.validate_engine_bundle(baseline)
    cand_info = mod.validate_engine_bundle(candidate)
    assert base_info["source_attribution"] == "unproven"
    assert cand_info["source_attribution"] == "unproven"
    assert base_info["native_source_inputs"] is None
    result = mod.require_native_only_bundle_delta(base_info, cand_info)
    assert result["source_attribution"] == "unproven"
    assert result["changed_source_inputs"] is None

    records = [
        {
            "path": "scrabble_native/src/lib.rs",
            "sha256": _sha256_bytes(b"fn a() {}"),
            "size": 8,
            "mtime_ns": 1,
        }
    ]
    _attach_native_source(mod, candidate, records)
    mixed = mod.require_native_only_bundle_delta(
        mod.validate_engine_bundle(baseline),
        mod.validate_engine_bundle(candidate),
    )
    assert mixed["source_attribution"] == "unproven"
    assert mixed["changed_source_inputs"] is None

    broken = _make_bundle(tmp_path / "broken.zip", _engine_files(b"native-c"))
    sidecar = broken.with_suffix(".manifest.json")
    payload = json.loads(sidecar.read_text(encoding="utf-8"))
    payload["native_source_inputs"] = records
    payload["native_source_tree_digest"] = "0" * 64
    sidecar.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with pytest.raises(SystemExit, match="native_source_tree_digest"):
        mod.validate_engine_bundle(broken)


def test_validate_only_does_not_retire_and_allows_shared_seed_block(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    experiments = tmp_path / "experiments"
    _bind(mod, monkeypatch, registry, experiments, lexicon, opening)
    before = registry.read_bytes()
    code = mod.main(
        [
            "--baseline-bundle",
            str(baseline),
            "--candidate-bundle",
            str(candidate),
            "--base-seed",
            "20999201",
            "--games",
            "40",
            "--lexicon",
            str(lexicon),
            "--opening",
            str(opening),
            "--validate-only",
        ]
    )
    assert code == 0
    assert registry.read_bytes() == before
    assert _row_status(mod, registry, 20999201, 40) == "RESERVED_NOT_INVOKED"


def _stub_arms(mod, monkeypatch, *, fail_arm: str | None = None, omit_metric: bool = False):
    calls: list[str] = []

    def fake_movegen(**kwargs):
        calls.append(f"movegen:{kwargs['role']}")
        if fail_arm == kwargs["role"] and kwargs.get("kind") == "movegen":
            raise SystemExit("movegen boom")
        payload = _movegen(100.0 if kwargs["role"] == "baseline" else 200.0)
        if omit_metric and kwargs["role"] == "candidate":
            payload.pop("legal_plays_per_sec")
        return payload

    def fake_match(**kwargs):
        calls.append(f"match:{kwargs['role']}")
        if fail_arm == kwargs["role"]:
            raise SystemExit("match boom")
        base_seed = kwargs["base_seed"]
        games = kwargs["games"]
        if kwargs["role"] == "baseline":
            rows = [_game_row(i, base_seed, outcome=0.0, spread=0, wall=2.0) for i in range(games)]
        else:
            rows = [_game_row(i, base_seed, outcome=1.0, spread=4, wall=1.0) for i in range(games)]
        panel = _panel(
            base_seed,
            games,
            rows,
            search_rollout_depth=int(kwargs.get("search_rollout_depth", 1)),
        )
        Path(kwargs["panel_json"]).write_text(json.dumps(panel), encoding="utf-8")
        return panel

    monkeypatch.setattr(mod, "run_isolated_movegen", lambda **kw: fake_movegen(kind="movegen", **kw))
    monkeypatch.setattr(mod, "run_isolated_match", fake_match)
    return calls


def test_success_marks_invoked_then_consumed_and_pairs_same_seeds(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    experiments = tmp_path / "experiments"
    _bind(mod, monkeypatch, registry, experiments, lexicon, opening)
    seen: list[str] = []

    orig_movegen = None

    calls = _stub_arms(mod, monkeypatch)

    def wrap_match(**kwargs):
        seen.append(_row_status(mod, registry, 20999201, 40) or "")
        return mod.run_isolated_match.__wrapped__(**kwargs) if hasattr(mod.run_isolated_match, "__wrapped__") else None

    # re-bind with status capture
    inner_match = mod.run_isolated_match

    def capturing_match(**kwargs):
        seen.append(_row_status(mod, registry, 20999201, 40) or "")
        return inner_match(**kwargs)

    monkeypatch.setattr(mod, "run_isolated_match", capturing_match)
    code = mod.main(
        [
            "--baseline-bundle",
            str(baseline),
            "--candidate-bundle",
            str(candidate),
            "--base-seed",
            "20999201",
            "--games",
            "40",
            "--lexicon",
            str(lexicon),
            "--opening",
            str(opening),
        ]
    )
    assert code == 0
    assert seen == ["INVOKED_RETIRED", "INVOKED_RETIRED"]
    assert _row_status(mod, registry, 20999201, 40) == "CONSUMED"
    artifact = experiments / "BENCH-paired-prescreen-20999201.json"
    payload = json.loads(artifact.read_text(encoding="utf-8"))
    assert payload["screen_kind"] == "internal_heuristic_pre_screen"
    assert payload["promotion"] is False
    assert payload["opponent_is_macondo"] is False
    assert "Macondo" in payload["Win Rate vs. Baseline/Macondo"]
    assert not isinstance(payload["Win Rate vs. Baseline/Macondo"], (int, float))
    assert "Win Rate" not in payload or payload.get("Win Rate") is None
    assert payload["seeds"]["game_seeds"][0] == 20999201
    assert payload["paired"]["n_pairs"] == 40
    expected_calls = []
    for index in range(mod.MOVEGEN_BATCHES):
        if index % 2 == 0:
            expected_calls.extend(["movegen:baseline", "movegen:candidate"])
        else:
            expected_calls.extend(["movegen:candidate", "movegen:baseline"])
    expected_calls.extend(["match:baseline", "match:candidate"])
    assert calls == expected_calls
    assert payload["movegen"]["candidate_over_baseline_ratio"] == pytest.approx(2.0)
    assert payload["movegen"]["batch_count"] == mod.MOVEGEN_BATCHES
    assert payload["movegen"]["timed_reps_per_batch"] == 20
    assert len(payload["movegen"]["baseline_legal_plays_per_sec_per_batch"]) == mod.MOVEGEN_BATCHES
    assert len(payload["movegen"]["candidate_legal_plays_per_sec_per_batch"]) == mod.MOVEGEN_BATCHES
    assert payload["movegen"]["ratio_ci95"][0] == pytest.approx(2.0)
    assert payload["movegen"]["ratio_ci95"][1] == pytest.approx(2.0)
    assert payload["movegen"]["arithmetic_delta"]["mean"] == pytest.approx(100.0)
    assert payload["movegen"]["ci_method"] == mod.MOVEGEN_CI_METHOD
    assert payload["movegen"]["timed_excludes_warmup_and_startup"] is True
    assert payload["baseline_bundle"]["identity_unproven_vs_four_game_arm"] is True
    assert payload["ci_method"] == mod.CI_METHOD
    assert payload["artifact_path"] == str(artifact)
    assert payload["bundle_comparison"]["non_native_files_identical"] is True
    assert payload["bundle_comparison"]["exactly_one_native_extension_per_bundle"] is True


def test_baseline_arm_failure_leaves_invoked_retired(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    _bind(mod, monkeypatch, registry, tmp_path / "experiments", lexicon, opening)
    _stub_arms(mod, monkeypatch, fail_arm="baseline")
    with pytest.raises(SystemExit, match="boom"):
        mod.main(
            [
                "--baseline-bundle",
                str(baseline),
                "--candidate-bundle",
                str(candidate),
                "--base-seed",
                "20999201",
                "--games",
                "40",
                "--lexicon",
                str(lexicon),
                "--opening",
                str(opening),
            ]
        )
    assert _row_status(mod, registry, 20999201, 40) == "INVOKED_RETIRED"


def test_candidate_arm_failure_leaves_invoked_retired(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    _bind(mod, monkeypatch, registry, tmp_path / "experiments", lexicon, opening)
    _stub_arms(mod, monkeypatch, fail_arm="candidate")
    with pytest.raises(SystemExit, match="boom"):
        mod.main(
            [
                "--baseline-bundle",
                str(baseline),
                "--candidate-bundle",
                str(candidate),
                "--base-seed",
                "20999201",
                "--games",
                "40",
                "--lexicon",
                str(lexicon),
                "--opening",
                str(opening),
            ]
        )
    assert _row_status(mod, registry, 20999201, 40) == "INVOKED_RETIRED"


def test_overwrite_does_not_reuse_consumed_block(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    consumed = RESERVED_BLOCK.replace("RESERVED_NOT_INVOKED", "CONSUMED")
    registry = _write_registry(tmp_path / "benchmark-seeds.md", consumed)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    _bind(mod, monkeypatch, registry, tmp_path / "experiments", lexicon, opening)
    _stub_arms(mod, monkeypatch)
    with pytest.raises(SystemExit):
        mod.main(
            [
                "--baseline-bundle",
                str(baseline),
                "--candidate-bundle",
                str(candidate),
                "--base-seed",
                "20999201",
                "--games",
                "40",
                "--lexicon",
                str(lexicon),
                "--opening",
                str(opening),
                "--overwrite",
            ]
        )
    assert _row_status(mod, registry, 20999201, 40) == "CONSUMED"


def test_isolated_subprocess_sets_extract_pythonpath_and_serial_cwd(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    extract = tmp_path / "extract"
    extract.mkdir()
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_native").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("", encoding="utf-8")
    (extract / "scrabble_native" / "__init__.py").write_text("", encoding="utf-8")
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    captured: list[dict] = []

    def fake_run(cmd, **kwargs):
        captured.append({"cmd": cmd, "cwd": kwargs.get("cwd"), "env": kwargs.get("env")})
        payload = _movegen(12.0)
        payload["loaded_scrabble_engine"] = str(extract / "scrabble_engine" / "__init__.py")
        payload["loaded_scrabble_native"] = str(extract / "scrabble_native" / "__init__.py")
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(payload), stderr="")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    result = mod.run_isolated_movegen(
        python=Path(sys.executable),
        extract_root=extract,
        role="baseline",
        lexicon_path=lexicon,
        opening_path=opening,
        bundle_info={"bundle_zip_sha256": "abc", "native_sha256": "def"},
    )
    assert result["legal_plays_per_sec"] == 12.0
    assert captured[0]["cwd"] == str(extract)
    assert captured[0]["env"]["PYTHONPATH"] == str(extract)
    assert captured[0]["env"]["SCRABBLE_ENGINE"] == "rust"
    assert captured[0]["env"]["SCRABBLE_NATIVE"] == "1"
    assert captured[0]["env"]["PAIRED_BATCH"] == "0"
    assert "mitsake" not in captured[0]["env"]["PYTHONPATH"].replace("\\", "/").split(";")[0]


def test_report_labels_identity_unproven_and_not_promotion():
    mod = _load_mod()
    assert "unproven" in mod.BASELINE_BUNDLE_IDENTITY.lower()
    assert "not claimed" in mod.BASELINE_BUNDLE_IDENTITY.lower() or "unproven" in mod.BASELINE_BUNDLE_IDENTITY.lower()
    assert "pre-screen" in mod.SCREEN_KIND.replace("_", " ") or mod.SCREEN_KIND == "internal_heuristic_pre_screen"


def test_accepts_bundles_that_differ_only_in_native_bytes(tmp_path: Path):
    mod = _load_mod()
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native-a"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"native-b"))
    result = mod.require_native_only_bundle_delta(
        mod.validate_engine_bundle(baseline),
        mod.validate_engine_bundle(candidate),
    )
    assert result["constraint"]
    assert "native" in result["constraint"].lower()
    assert result["non_native_files_identical"] is True
    assert result["native_bytes_differ"] is True
    assert result["abi_identical"] is True
    assert result["exactly_one_native_extension_per_bundle"] is True


def test_rejects_python_agent_or_game_changes(tmp_path: Path):
    mod = _load_mod()
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"same-native"))
    for field, payload in (
        ("scrabble_engine/agents.py", b"# agents changed"),
        ("scrabble_engine/game.py", b"# game changed"),
        ("scrabble_engine/match_eval.py", b"# match_eval changed"),
        ("scrabble_native/__init__.py", b"# native init changed"),
    ):
        candidate = _make_bundle(
            tmp_path / f"cand-{Path(field).name}.zip",
            _engine_files(b"same-native", python_overrides={field: payload}),
        )
        with pytest.raises(SystemExit, match=r"agents\.py|game\.py|match_eval\.py|__init__\.py|python"):
            mod.require_native_only_bundle_delta(
                mod.validate_engine_bundle(baseline),
                mod.validate_engine_bundle(candidate),
            )


def test_rejects_missing_or_extra_files(tmp_path: Path):
    mod = _load_mod()
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native"))
    extra = _make_bundle(
        tmp_path / "extra.zip",
        _engine_files(b"native", extra={"scrabble_engine/extra.py": b"# extra"}),
    )
    missing = _make_bundle(
        tmp_path / "missing.zip",
        {k: v for k, v in _engine_files(b"native").items() if k != "scrabble_engine/game.py"},
    )
    with pytest.raises(SystemExit, match="extra"):
        mod.require_native_only_bundle_delta(
            mod.validate_engine_bundle(baseline),
            mod.validate_engine_bundle(extra),
        )
    with pytest.raises(SystemExit, match="missing"):
        mod.require_native_only_bundle_delta(
            mod.validate_engine_bundle(baseline),
            mod.validate_engine_bundle(missing),
        )


def test_rejects_abi_mismatch(tmp_path: Path):
    mod = _load_mod()
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native", native_name=DEFAULT_NATIVE))
    candidate = _make_bundle(
        tmp_path / "cand.zip",
        _engine_files(b"native", native_name=LINUX_NATIVE),
    )
    with pytest.raises(SystemExit, match="ABI|platform"):
        mod.require_native_only_bundle_delta(
            mod.validate_engine_bundle(baseline),
            mod.validate_engine_bundle(candidate),
        )


def test_python_diff_rejected_before_seed_lifecycle_mutates(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native"))
    candidate = _make_bundle(
        tmp_path / "cand.zip",
        _engine_files(b"native", python_overrides={"scrabble_engine/agents.py": b"# agents changed"}),
    )
    _bind(mod, monkeypatch, registry, tmp_path / "experiments", lexicon, opening)
    _stub_arms(mod, monkeypatch)
    with pytest.raises(SystemExit, match=r"agents\.py|python"):
        mod.main(
            [
                "--baseline-bundle",
                str(baseline),
                "--candidate-bundle",
                str(candidate),
                "--base-seed",
                "20999201",
                "--games",
                "40",
                "--lexicon",
                str(lexicon),
                "--opening",
                str(opening),
            ]
        )
    assert _row_status(mod, registry, 20999201, 40) == "RESERVED_NOT_INVOKED"


def test_validate_only_records_native_only_equality(tmp_path: Path, monkeypatch, capsys):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"native-a"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"native-b"))
    _bind(mod, monkeypatch, registry, tmp_path / "experiments", lexicon, opening)
    code = mod.main(
        [
            "--baseline-bundle",
            str(baseline),
            "--candidate-bundle",
            str(candidate),
            "--base-seed",
            "20999201",
            "--games",
            "40",
            "--lexicon",
            str(lexicon),
            "--opening",
            str(opening),
            "--validate-only",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["bundle_comparison"]["non_native_files_identical"] is True
    assert payload["bundle_comparison"]["native_bytes_differ"] is True
    assert "native" in payload["bundle_comparison"]["constraint"].lower()


def test_snapshot_from_system_python_reinvokes_venv_and_forwards_args(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    venv_py = tmp_path / "python.exe"
    venv_py.write_bytes(b"")
    monkeypatch.setattr(mod, "running_under_mitsake_venv", lambda: False)
    monkeypatch.setattr(mod, "venv_python", lambda: venv_py)
    snapshot_calls: list[tuple] = []
    forwarded: list[list[str]] = []

    def fake_call(cmd):
        forwarded.append(list(cmd))
        return 0

    monkeypatch.setattr(mod.subprocess, "call", fake_call)
    monkeypatch.setattr(
        mod,
        "snapshot_current_engine_bundle",
        lambda *a, **k: snapshot_calls.append((a, k)) or (tmp_path / "m.json", {}),
    )
    argv = ["--snapshot-candidate", str(tmp_path / "cand.zip"), "--overwrite"]
    assert mod.main(argv) == 0
    assert snapshot_calls == []
    assert forwarded == [[str(venv_py), str(MODULE_PATH), *argv]]


def test_snapshot_runs_only_after_venv_check(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    monkeypatch.setattr(mod, "running_under_mitsake_venv", lambda: True)
    snapshot_calls: list[Path] = []

    def fake_snapshot(path, overwrite=False):
        snapshot_calls.append(path)
        return tmp_path / "m.json", {}

    monkeypatch.setattr(mod, "snapshot_current_engine_bundle", fake_snapshot)
    monkeypatch.setattr(
        mod.subprocess,
        "call",
        lambda cmd: (_ for _ in ()).throw(AssertionError(f"unexpected reinvoke {cmd}")),
    )
    out = tmp_path / "cand.zip"
    assert mod.main(["--snapshot-candidate", str(out)]) == 0
    assert snapshot_calls == [out]


def test_movegen_batch_order_alternates_and_interval_math():
    mod = _load_mod()
    assert mod.MOVEGEN_BATCHES == 20
    assert [mod.movegen_batch_first_role(i) for i in range(4)] == [
        "baseline",
        "candidate",
        "baseline",
        "candidate",
    ]
    batches = []
    baseline_rates = []
    candidate_rates = []
    for index in range(mod.MOVEGEN_BATCHES):
        baseline_rate = 100.0 + index
        candidate_rate = 150.0 + 2 * index
        baseline_rates.append(baseline_rate)
        candidate_rates.append(candidate_rate)
        batches.append(
            {
                "batch_index": index,
                "first_role": mod.movegen_batch_first_role(index),
                "baseline": _movegen(baseline_rate),
                "candidate": _movegen(candidate_rate),
            }
        )
    summary = mod.summarize_paired_movegen_batches(batches)
    log_ratios = [math.log(c / b) for b, c in zip(baseline_rates, candidate_rates)]
    deltas = [c - b for b, c in zip(baseline_rates, candidate_rates)]
    expected_log = mod.mean_ci95(log_ratios)
    expected_delta = mod.mean_ci95(deltas)
    assert summary["batch_count"] == 20
    assert summary["first_role_per_batch"][0] == "baseline"
    assert summary["first_role_per_batch"][1] == "candidate"
    assert summary["baseline_legal_plays_per_sec_per_batch"] == baseline_rates
    assert summary["candidate_legal_plays_per_sec_per_batch"] == candidate_rates
    assert summary["candidate_over_baseline_ratio"] == pytest.approx(math.exp(expected_log["mean"]))
    assert summary["ratio_ci95"][0] == pytest.approx(math.exp(expected_log["ci95"][0]))
    assert summary["ratio_ci95"][1] == pytest.approx(math.exp(expected_log["ci95"][1]))
    assert summary["ratio_ci95"][0] < summary["candidate_over_baseline_ratio"] < summary["ratio_ci95"][1]
    assert summary["arithmetic_delta"]["mean"] == pytest.approx(expected_delta["mean"])
    assert summary["arithmetic_delta"]["ci95"][0] == pytest.approx(expected_delta["ci95"][0])
    assert summary["arithmetic_delta"]["ci95"][1] == pytest.approx(expected_delta["ci95"][1])
    assert summary["ci_method"] == mod.MOVEGEN_CI_METHOD
    assert summary["timed_excludes_warmup_and_startup"] is True


def test_movegen_batches_fail_closed_on_missing_rate_or_wrong_order():
    mod = _load_mod()
    good = [
        {
            "batch_index": i,
            "first_role": mod.movegen_batch_first_role(i),
            "baseline": _movegen(100.0),
            "candidate": _movegen(110.0),
        }
        for i in range(mod.MOVEGEN_BATCHES)
    ]
    missing = [dict(row) for row in good]
    missing[3] = dict(missing[3])
    missing[3]["candidate"] = {"timed_wall_seconds": 0.1}
    with pytest.raises(SystemExit, match="moves/sec|legal_plays"):
        mod.summarize_paired_movegen_batches(missing)
    wrong_order = [dict(row) for row in good]
    wrong_order[1] = dict(wrong_order[1])
    wrong_order[1]["first_role"] = "baseline"
    with pytest.raises(SystemExit, match="order"):
        mod.summarize_paired_movegen_batches(wrong_order)
    with pytest.raises(SystemExit, match="batches"):
        mod.summarize_paired_movegen_batches(good[:19])


def test_paired_movegen_runner_alternates_measurement_order(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    roles: list[tuple[int, str]] = []

    def fake_movegen(**kwargs):
        roles.append((kwargs["batch_index"], kwargs["role"]))
        return _movegen(120.0 if kwargs["role"] == "baseline" else 180.0)

    monkeypatch.setattr(mod, "run_isolated_movegen", fake_movegen)
    extract_a = tmp_path / "base"
    extract_b = tmp_path / "cand"
    extract_a.mkdir()
    extract_b.mkdir()
    summary = mod.run_paired_movegen_batches(
        python=Path(sys.executable),
        baseline_extract=extract_a,
        candidate_extract=extract_b,
        lexicon_path=tmp_path / "nwl23.txt",
        opening_path=tmp_path / "opening.json",
        baseline_info={},
        candidate_info={},
    )
    expected = []
    for index in range(mod.MOVEGEN_BATCHES):
        if index % 2 == 0:
            expected.extend([(index, "baseline"), (index, "candidate")])
        else:
            expected.extend([(index, "candidate"), (index, "baseline")])
    assert roles == expected
    assert summary["batch_count"] == 20
    assert summary["candidate_over_baseline_ratio"] == pytest.approx(1.5)


def _isolation(extract: Path, *, native_sha: str, native_name: str = "scrabble_native.cp313-win_amd64.pyd") -> dict:
    return {
        "loaded_scrabble_engine": str((extract / "scrabble_engine" / "__init__.py").resolve()),
        "loaded_scrabble_native": str((extract / "scrabble_native" / native_name).resolve()),
        "loaded_native_sha256": native_sha,
        "extract_root": str(extract.resolve()),
    }


def test_require_match_isolation_accepts_extract_native_hash(tmp_path: Path):
    mod = _load_mod()
    extract = tmp_path / "extract"
    native = extract / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    native.parent.mkdir(parents=True)
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("# e", encoding="utf-8")
    native.write_bytes(b"native-bytes")
    digest = _sha256_bytes(b"native-bytes")
    cleaned = mod.require_match_isolation(
        _isolation(extract, native_sha=digest),
        extract_root=extract,
        expected_native_sha256=digest,
    )
    assert cleaned["loaded_native_sha256"] == digest
    assert Path(cleaned["loaded_scrabble_native"]).is_relative_to(extract.resolve())
    assert Path(cleaned["loaded_scrabble_engine"]).is_relative_to(extract.resolve())


def test_require_match_isolation_rejects_wrong_loaded_native_path(tmp_path: Path):
    mod = _load_mod()
    extract = tmp_path / "extract"
    extract.mkdir()
    outside = tmp_path / "venv" / "scrabble_native.cp313-win_amd64.pyd"
    outside.parent.mkdir()
    outside.write_bytes(b"native-bytes")
    digest = _sha256_bytes(b"native-bytes")
    isolation = _isolation(extract, native_sha=digest)
    isolation["loaded_scrabble_native"] = str(outside)
    isolation["loaded_scrabble_engine"] = str(extract / "scrabble_engine" / "__init__.py")
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("# e", encoding="utf-8")
    with pytest.raises(SystemExit, match="native|extract|isolation"):
        mod.require_match_isolation(
            isolation,
            extract_root=extract,
            expected_native_sha256=digest,
        )


def test_require_match_isolation_rejects_wrong_native_hash(tmp_path: Path):
    mod = _load_mod()
    extract = tmp_path / "extract"
    native = extract / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    native.parent.mkdir(parents=True)
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("# e", encoding="utf-8")
    native.write_bytes(b"native-bytes")
    isolation = _isolation(extract, native_sha=_sha256_bytes(b"native-bytes"))
    with pytest.raises(SystemExit, match="sha256|hash"):
        mod.require_match_isolation(
            isolation,
            extract_root=extract,
            expected_native_sha256=_sha256_bytes(b"other-native"),
        )


def test_isolated_match_launcher_is_not_bare_module_and_records_isolation(
    tmp_path: Path, monkeypatch
):
    mod = _load_mod()
    extract = tmp_path / "extract"
    extract.mkdir()
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_native").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("", encoding="utf-8")
    native = extract / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    native.write_bytes(b"pyd")
    digest = _sha256_bytes(b"pyd")
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    panel_json = tmp_path / "panel.json"
    captured: list[dict] = []

    def fake_run(cmd, **kwargs):
        captured.append({"cmd": cmd, "cwd": kwargs.get("cwd"), "env": kwargs.get("env")})
        env = kwargs.get("env") or {}
        iso_path = Path(env["PAIRED_ISOLATION_JSON"])
        iso_path.write_text(json.dumps(_isolation(extract, native_sha=digest)), encoding="utf-8")
        panel = _panel(20999201, 40, [_game_row(i, 20999201, outcome=0.0, spread=0, wall=1.0) for i in range(40)])
        panel_json.write_text(json.dumps(panel), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    report = mod.run_isolated_match(
        python=Path(sys.executable),
        extract_root=extract,
        role="baseline",
        base_seed=20999201,
        games=40,
        lexicon_path=lexicon,
        panel_json=panel_json,
        overwrite=False,
        bundle_info={"native_sha256": digest},
    )
    assert captured[0]["cwd"] == str(extract)
    assert captured[0]["env"]["PYTHONPATH"] == str(extract)
    assert captured[0]["env"]["PAIRED_NATIVE_SHA256"] == digest
    assert captured[0]["env"]["PAIRED_EXTRACT_ROOT"] == str(extract.resolve())
    assert "-m" not in captured[0]["cmd"]
    assert "scrabble_engine.match_eval" not in captured[0]["cmd"]
    assert captured[0]["cmd"][1] == "-c"
    assert "scrabble_native.scrabble_native" in captured[0]["cmd"][2]
    assert "--agent-a" in captured[0]["cmd"]
    assert captured[0]["cmd"][captured[0]["cmd"].index("--search-rollout-depth") + 1] == "1"
    assert captured[0]["cmd"][captured[0]["cmd"].index("--candidates") + 1] == "6"
    assert captured[0]["cmd"][captured[0]["cmd"].index("--trials") + 1] == "4"
    assert captured[0]["cmd"][captured[0]["cmd"].index("--search-reply-eval") + 1] == "max_score"
    assert captured[0]["cmd"][captured[0]["cmd"].index("--search-rollout-utility") + 1] == "legacy"
    assert captured[0]["cmd"][captured[0]["cmd"].index("--endgame") + 1] == "wespa_double"
    assert report["loaded_native_sha256"] == digest
    assert report["loaded_scrabble_engine"]
    assert report["loaded_scrabble_native"]


def test_isolated_match_mock_wrong_loaded_native_path_fails(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    extract = tmp_path / "extract"
    extract.mkdir()
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("", encoding="utf-8")
    outside = tmp_path / "site-packages" / "scrabble_native.cp313-win_amd64.pyd"
    outside.parent.mkdir()
    outside.write_bytes(b"pyd")
    digest = _sha256_bytes(b"pyd")
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    panel_json = tmp_path / "panel.json"

    def fake_run(cmd, **kwargs):
        env = kwargs.get("env") or {}
        iso = _isolation(extract, native_sha=digest)
        iso["loaded_scrabble_native"] = str(outside)
        Path(env["PAIRED_ISOLATION_JSON"]).write_text(json.dumps(iso), encoding="utf-8")
        panel_json.write_text(json.dumps(_panel(1, 40, [_game_row(i, 1, outcome=0.0, spread=0, wall=1.0) for i in range(40)])), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    with pytest.raises(SystemExit, match="native|extract|isolation"):
        mod.run_isolated_match(
            python=Path(sys.executable),
            extract_root=extract,
            role="baseline",
            base_seed=1,
            games=40,
            lexicon_path=lexicon,
            panel_json=panel_json,
            overwrite=False,
            bundle_info={"native_sha256": digest},
        )


def test_isolated_match_mock_wrong_loaded_native_hash_fails(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    extract = tmp_path / "extract"
    extract.mkdir()
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_native").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("", encoding="utf-8")
    native = extract / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    native.write_bytes(b"pyd")
    digest = _sha256_bytes(b"pyd")
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    panel_json = tmp_path / "panel.json"

    def fake_run(cmd, **kwargs):
        env = kwargs.get("env") or {}
        iso = _isolation(extract, native_sha=_sha256_bytes(b"different"))
        Path(env["PAIRED_ISOLATION_JSON"]).write_text(json.dumps(iso), encoding="utf-8")
        panel_json.write_text(json.dumps(_panel(1, 40, [_game_row(i, 1, outcome=0.0, spread=0, wall=1.0) for i in range(40)])), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    with pytest.raises(SystemExit, match="sha256|hash"):
        mod.run_isolated_match(
            python=Path(sys.executable),
            extract_root=extract,
            role="candidate",
            base_seed=1,
            games=40,
            lexicon_path=lexicon,
            panel_json=panel_json,
            overwrite=False,
            bundle_info={"native_sha256": digest},
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("agent_a", "heuristic"),
        ("agent_b", "search"),
        ("search_backend", "python"),
        ("movegen_backend", "python"),
        ("lexicon", "csw21"),
        ("candidates", 12),
        ("trials", 8),
        ("endgame_mode", "single"),
        ("search_reply_eval", "equity"),
        ("search_rollout_utility", "klv2"),
        ("search_rollout_depth", 2),
        ("truncated_games", 1),
        ("scheduled_games", 39),
        ("games", 39),
    ],
)
def test_panel_metadata_mismatch_fails_before_pairing(field, value):
    mod = _load_mod()
    base_seed = 20999201
    games = 40
    rows = [_game_row(i, base_seed, outcome=0.0, spread=0, wall=1.0) for i in range(games)]
    baseline = _panel(base_seed, games, rows)
    candidate = _panel(base_seed, games, rows)
    candidate[field] = value
    with pytest.raises(SystemExit, match=field):
        mod.pair_and_summarize(baseline, candidate, base_seed=base_seed, games=games)


def test_panel_config_mismatch_leaves_invoked_retired_and_skips_summary(
    tmp_path: Path, monkeypatch
):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    experiments = tmp_path / "experiments"
    _bind(mod, monkeypatch, registry, experiments, lexicon, opening)

    def fake_movegen(**kwargs):
        return _movegen(100.0 if kwargs["role"] == "baseline" else 200.0)

    def fake_match(**kwargs):
        base_seed = kwargs["base_seed"]
        games = kwargs["games"]
        rows = [_game_row(i, base_seed, outcome=0.0, spread=0, wall=1.0) for i in range(games)]
        panel = _panel(base_seed, games, rows)
        if kwargs["role"] == "candidate":
            panel["search_backend"] = "python"
        Path(kwargs["panel_json"]).write_text(json.dumps(panel), encoding="utf-8")
        return panel

    monkeypatch.setattr(mod, "run_isolated_movegen", fake_movegen)
    monkeypatch.setattr(mod, "run_isolated_match", fake_match)
    with pytest.raises(SystemExit, match="search_backend"):
        mod.main(
            [
                "--baseline-bundle",
                str(baseline),
                "--candidate-bundle",
                str(candidate),
                "--base-seed",
                "20999201",
                "--games",
                "40",
                "--lexicon",
                str(lexicon),
                "--opening",
                str(opening),
            ]
        )
    assert _row_status(mod, registry, 20999201, 40) == "INVOKED_RETIRED"
    assert not (experiments / "BENCH-paired-prescreen-20999201.json").exists()


def test_success_artifact_records_loaded_native_paths_and_hashes(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    registry = _write_registry(tmp_path / "benchmark-seeds.md", RESERVED_BLOCK)
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    opening = tmp_path / "opening.json"
    opening.write_text("{}", encoding="utf-8")
    baseline = _make_bundle(tmp_path / "base.zip", _engine_files(b"b"))
    candidate = _make_bundle(tmp_path / "cand.zip", _engine_files(b"c"))
    experiments = tmp_path / "experiments"
    _bind(mod, monkeypatch, registry, experiments, lexicon, opening)

    def fake_movegen(**kwargs):
        return _movegen(100.0 if kwargs["role"] == "baseline" else 200.0)

    def fake_match(**kwargs):
        base_seed = kwargs["base_seed"]
        games = kwargs["games"]
        rows = [_game_row(i, base_seed, outcome=0.0 if kwargs["role"] == "baseline" else 1.0, spread=0 if kwargs["role"] == "baseline" else 4, wall=2.0 if kwargs["role"] == "baseline" else 1.0) for i in range(games)]
        panel = _panel(base_seed, games, rows)
        digest = "ab" * 32 if kwargs["role"] == "baseline" else "cd" * 32
        panel["loaded_scrabble_engine"] = f"{kwargs['extract_root']}/scrabble_engine/__init__.py"
        panel["loaded_scrabble_native"] = f"{kwargs['extract_root']}/scrabble_native/ext.pyd"
        panel["loaded_native_sha256"] = digest
        Path(kwargs["panel_json"]).write_text(json.dumps(panel), encoding="utf-8")
        return panel

    monkeypatch.setattr(mod, "run_isolated_movegen", fake_movegen)
    monkeypatch.setattr(mod, "run_isolated_match", fake_match)
    assert mod.main(
        [
            "--baseline-bundle",
            str(baseline),
            "--candidate-bundle",
            str(candidate),
            "--base-seed",
            "20999201",
            "--games",
            "40",
            "--lexicon",
            str(lexicon),
            "--opening",
            str(opening),
        ]
    ) == 0
    payload = json.loads((experiments / "BENCH-paired-prescreen-20999201.json").read_text(encoding="utf-8"))
    assert payload["baseline_match_isolation"]["loaded_native_sha256"] == "ab" * 32
    assert payload["candidate_match_isolation"]["loaded_native_sha256"] == "cd" * 32
    assert "scrabble_engine" in payload["baseline_match_isolation"]["loaded_scrabble_engine"]
    assert "scrabble_native" in payload["candidate_match_isolation"]["loaded_scrabble_native"]


def test_match_eval_cli_args_default_depth_one_and_requested_depth_two(tmp_path: Path):
    mod = _load_mod()
    panel = tmp_path / "panel.json"
    lexicon = tmp_path / "nwl23.txt"
    default_args = mod.match_eval_cli_args(
        games=40,
        base_seed=20999201,
        lexicon_path=lexicon,
        panel_json=panel,
        overwrite=False,
    )
    assert default_args[default_args.index("--search-rollout-depth") + 1] == "1"
    assert default_args[default_args.index("--candidates") + 1] == "6"
    assert default_args[default_args.index("--trials") + 1] == "4"
    assert default_args[default_args.index("--search-reply-eval") + 1] == "max_score"
    assert default_args[default_args.index("--search-rollout-utility") + 1] == "legacy"
    assert default_args[default_args.index("--endgame") + 1] == "wespa_double"
    depth_two_args = mod.match_eval_cli_args(
        games=40,
        base_seed=20999201,
        lexicon_path=lexicon,
        panel_json=panel,
        overwrite=False,
        search_rollout_depth=2,
    )
    assert depth_two_args[depth_two_args.index("--search-rollout-depth") + 1] == "2"
    assert depth_two_args[depth_two_args.index("--candidates") + 1] == "6"
    assert depth_two_args[depth_two_args.index("--trials") + 1] == "4"


def test_pair_and_summarize_accepts_depth_two_when_expected():
    mod = _load_mod()
    base_seed = 20999201
    games = 40
    rows = [_game_row(i, base_seed, outcome=0.0, spread=0, wall=1.0) for i in range(games)]
    baseline = _panel(base_seed, games, rows, search_rollout_depth=2)
    candidate = _panel(base_seed, games, rows, search_rollout_depth=2)
    paired = mod.pair_and_summarize(
        baseline,
        candidate,
        base_seed=base_seed,
        games=games,
        search_rollout_depth=2,
    )
    assert paired["n_pairs"] == 40
    with pytest.raises(SystemExit, match="search_rollout_depth"):
        mod.pair_and_summarize(
            _panel(base_seed, games, rows, search_rollout_depth=1),
            candidate,
            base_seed=base_seed,
            games=games,
            search_rollout_depth=2,
        )


def test_isolated_match_cli_uses_requested_rollout_depth(tmp_path: Path, monkeypatch):
    mod = _load_mod()
    extract = tmp_path / "extract"
    extract.mkdir()
    (extract / "scrabble_engine").mkdir()
    (extract / "scrabble_native").mkdir()
    (extract / "scrabble_engine" / "__init__.py").write_text("", encoding="utf-8")
    native = extract / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    native.write_bytes(b"pyd")
    digest = _sha256_bytes(b"pyd")
    lexicon = tmp_path / "nwl23.txt"
    lexicon.write_text("AA\n", encoding="utf-8")
    panel_json = tmp_path / "panel.json"
    captured: list[dict] = []

    def fake_run(cmd, **kwargs):
        captured.append({"cmd": cmd, "env": kwargs.get("env")})
        env = kwargs.get("env") or {}
        Path(env["PAIRED_ISOLATION_JSON"]).write_text(
            json.dumps(_isolation(extract, native_sha=digest)), encoding="utf-8"
        )
        panel = _panel(
            20999201,
            40,
            [_game_row(i, 20999201, outcome=0.0, spread=0, wall=1.0) for i in range(40)],
            search_rollout_depth=2,
        )
        panel_json.write_text(json.dumps(panel), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    mod.run_isolated_match(
        python=Path(sys.executable),
        extract_root=extract,
        role="baseline",
        base_seed=20999201,
        games=40,
        lexicon_path=lexicon,
        panel_json=panel_json,
        overwrite=False,
        bundle_info={"native_sha256": digest},
        search_rollout_depth=2,
    )
    cmd = captured[0]["cmd"]
    assert cmd[cmd.index("--search-rollout-depth") + 1] == "2"

