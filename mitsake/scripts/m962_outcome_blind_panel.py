"""Outcome-blind EX-043 wrapper for M-962 (no per-game spread/score/wall on stdout).

Loads ``scripts.ex043_macondo_panel`` from an explicit clean worktree at
``cf6cd80f7ba9545256b1a399a4bfde6c51121958``. Engine knobs stay on the
registered command. Does not request turn JSONL.

The interpreter may be an external main-checkout venv. PYTHONPATH and
PYO3_PYTHON are set/validated so worktree modules load from the clean tree.
Helper-trace ``wall_seconds`` is IPC/watchdog accounting only, never Macondo
thinking time.
"""

from __future__ import annotations

import argparse
import builtins
import hashlib
import importlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

REQUIRED_HEAD = "cf6cd80f7ba9545256b1a399a4bfde6c51121958"
HELPER_TRACE_ENV = "MITSAKE_MACONDO_HELPER_TRACE_JSONL"
_PROGRESS_RE = re.compile(r"^game (\d+)/(\d+) seed=(\d+)\b")
_REAL_PRINT = builtins.print


class M962IntegrityError(RuntimeError):
    """Missing, nonfinite, or mismatched M-962 measurement fields."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def helper_trace_byte_offset(path: Path) -> int:
    if not path.exists():
        return 0
    return path.stat().st_size


def read_appended_helper_records(path: Path, start_offset: int) -> list[dict[str, Any]]:
    if not path.exists():
        if start_offset == 0:
            raise M962IntegrityError("helper trace file was not created")
        raise M962IntegrityError("helper trace file disappeared")
    with path.open("rb") as handle:
        handle.seek(start_offset)
        chunk = handle.read()
    if not chunk:
        raise M962IntegrityError("no helper trace records appended for this game")
    if not chunk.endswith(b"\n"):
        raise M962IntegrityError("truncated helper trace record")
    records: list[dict[str, Any]] = []
    for line in chunk.decode("utf-8").splitlines():
        if not line.strip():
            raise M962IntegrityError("blank helper trace line")
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as exc:
            raise M962IntegrityError("non-JSON helper trace line") from exc
        if not isinstance(payload, dict):
            raise M962IntegrityError("helper trace record must be a JSON object")
        records.append(payload)
    return records


def _require_finite(name: str, value: object, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise M962IntegrityError(f"{name} missing or not numeric")
    number = float(value)
    if not math.isfinite(number):
        raise M962IntegrityError(f"{name} is nonfinite")
    if positive and number <= 0.0:
        raise M962IntegrityError(f"{name} must be positive")
    if nonnegative and number < 0.0:
        raise M962IntegrityError(f"{name} must be nonnegative")
    return number


def _sum_positive_decision_walls(by_decision: object, *, field: str) -> float:
    if not isinstance(by_decision, list) or not by_decision:
        raise M962IntegrityError(f"{field} missing")
    summed = 0.0
    for index, wall_ms in enumerate(by_decision):
        summed += _require_finite(f"{field}[{index}]", wall_ms, positive=True)
    return summed


def _ensure_mitsake_decision_wall_total(row: dict[str, Any]) -> None:
    """Canonical per-game source: top-level ``full_decision_wall_ms_by_decision``.

    ``play_search_vs_macondo`` does ``row.update(search_agent_game_diagnostics(...))``.
    That function returns a dict whose ``full_decision_wall_ms_by_decision`` key
    lands on the game row itself. Report-level ``search_diagnostics`` from
    ``ex043_macondo_panel`` is an aggregate, not a per-game nested object.
    Nested-only rows fail closed.
    """
    summed = _sum_positive_decision_walls(
        row.get("full_decision_wall_ms_by_decision"),
        field="full_decision_wall_ms_by_decision",
    )
    reported = row.get("full_decision_wall_ms_total")
    if reported is not None:
        total = _require_finite("full_decision_wall_ms_total", reported, positive=True)
        if not math.isclose(summed, total, rel_tol=0.0, abs_tol=1e-6):
            raise M962IntegrityError("full_decision_wall_ms_total does not match by-decision sum")
    row["full_decision_wall_ms_total"] = summed


def attach_and_validate_game_telemetry(
    row: dict[str, Any],
    helper_records: Sequence[dict[str, Any]],
    mitsake_process_cpu_seconds: object,
) -> dict[str, Any]:
    _ensure_mitsake_decision_wall_total(row)
    _require_finite("full_decision_wall_ms_total", row.get("full_decision_wall_ms_total"), positive=True)
    _require_finite("macondo_bestplay_wall_ms_total", row.get("macondo_bestplay_wall_ms_total"), positive=True)
    walls = row.get("macondo_bestplay_wall_ms_by_decision")
    errors = row.get("macondo_bestplay_context_errors")
    if not isinstance(walls, list) or not isinstance(errors, list):
        raise M962IntegrityError("Macondo BestPlay wall/context lists missing")
    if len(walls) != len(errors):
        raise M962IntegrityError("Macondo BestPlay wall and context_error counts differ")
    if len(helper_records) != len(walls):
        raise M962IntegrityError(
            f"helper call count {len(helper_records)} != Macondo decision count {len(walls)}"
        )
    for index, wall_ms in enumerate(walls):
        _require_finite(f"macondo_bestplay_wall_ms_by_decision[{index}]", wall_ms, positive=True)
    for index, context_error in enumerate(errors):
        if context_error != "":
            raise M962IntegrityError(
                f"Macondo context_error is not empty at decision {index}: {context_error!r}"
            )
    helper_wall = 0.0
    helper_cpu = 0.0
    timed_out = False
    cpu_limit = False
    for index, record in enumerate(helper_records):
        helper_wall += _require_finite(f"helper[{index}].wall_seconds", record.get("wall_seconds"), nonnegative=True)
        user = _require_finite(f"helper[{index}].user_cpu_seconds", record.get("user_cpu_seconds"), nonnegative=True)
        kernel = _require_finite(
            f"helper[{index}].kernel_cpu_seconds", record.get("kernel_cpu_seconds"), nonnegative=True
        )
        helper_cpu += user + kernel
        if record.get("timed_out") is not False:
            raise M962IntegrityError("helper timed_out is true or missing")
        if record.get("cpu_limit_fired") is not False:
            raise M962IntegrityError("helper cpu_limit_fired is true or missing")
        if record.get("returncode") != 0:
            raise M962IntegrityError("helper returncode is not success")
    mitsake_cpu = _require_finite("mitsake_process_cpu_seconds", mitsake_process_cpu_seconds, nonnegative=True)
    row["mitsake_process_cpu_seconds"] = mitsake_cpu
    row["macondo_process_cpu_seconds"] = helper_cpu
    row["macondo_helper_wall_seconds_total"] = helper_wall
    row["macondo_helper_call_count"] = len(helper_records)
    row["macondo_helper_timed_out"] = timed_out
    row["macondo_helper_cpu_limit_fired"] = cpu_limit
    return row


def sanitize_live_stdout_line(text: str) -> str:
    match = _PROGRESS_RE.match(text)
    if match is None:
        return text
    return f"game {match.group(1)}/{match.group(2)} seed={match.group(3)}"


def print_outcome_blind(*args: object, **kwargs: object) -> None:
    if args and isinstance(args[0], str) and len(args) == 1:
        args = (sanitize_live_stdout_line(args[0]),)
    return _REAL_PRINT(*args, **kwargs)


def wrap_play_search_vs_macondo(original: Callable[..., dict[str, Any]]) -> Callable[..., dict[str, Any]]:
    def wrapped(*args: object, **kwargs: object) -> dict[str, Any]:
        kwargs["collect_decision_wall"] = True
        kwargs["collect_macondo_bestplay_wall"] = True
        trace_env = os.environ.get(HELPER_TRACE_ENV)
        if not trace_env:
            raise M962IntegrityError(f"{HELPER_TRACE_ENV} is required")
        trace_path = Path(trace_env)
        start_offset = helper_trace_byte_offset(trace_path)
        cpu_started = time.process_time()
        row = original(*args, **kwargs)
        cpu_elapsed = time.process_time() - cpu_started
        if not isinstance(row, dict):
            raise M962IntegrityError("play_search_vs_macondo did not return a row dict")
        records = read_appended_helper_records(trace_path, start_offset)
        return attach_and_validate_game_telemetry(row, records, cpu_elapsed)

    return wrapped


def refuse_turn_jsonl_if_present(argv: Sequence[str]) -> None:
    for token in argv:
        if token == "--turn-jsonl-out" or token.startswith("--turn-jsonl-out="):
            raise M962IntegrityError("M-962 must not request --turn-jsonl-out")


def verify_isolated_worktree(worktree: Path) -> Path:
    resolved = worktree.resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise M962IntegrityError(f"isolated worktree does not exist: {worktree}")
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=resolved,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise M962IntegrityError(f"could not read worktree HEAD: {result.stderr.strip()}")
    head = result.stdout.strip()
    allow_live = os.environ.get("MITSAKE_PANEL_ALLOW_LIVE_HEAD", "").strip() == "1"
    if head != REQUIRED_HEAD and not allow_live:
        raise M962IntegrityError(f"worktree HEAD {head} != {REQUIRED_HEAD}")
    mitsake_root = resolved / "mitsake"
    if not (mitsake_root / "scripts" / "ex043_macondo_panel.py").is_file():
        raise M962IntegrityError("worktree is missing scripts/ex043_macondo_panel.py")
    if not (mitsake_root / "lexicons").is_dir():
        raise M962IntegrityError("worktree is missing mitsake/lexicons")
    return mitsake_root


def configure_worktree_runtime(mitsake_root: Path) -> dict[str, str]:
    """Bind PYTHONPATH to the worktree and PYO3_PYTHON to this interpreter."""
    worktree_mitsake = str(mitsake_root.resolve())
    interpreter = str(Path(sys.executable).resolve())
    existing_pythonpath = os.environ.get("PYTHONPATH", "")
    parts = [part for part in existing_pythonpath.split(os.pathsep) if part]
    resolved_parts = [str(Path(part).resolve()) for part in parts]
    if not resolved_parts:
        os.environ["PYTHONPATH"] = worktree_mitsake
    elif resolved_parts[0] != worktree_mitsake:
        raise M962IntegrityError(
            f"PYTHONPATH must start with worktree mitsake {worktree_mitsake}; got {existing_pythonpath}"
        )
    if sys.path[:1] != [worktree_mitsake]:
        sys.path.insert(0, worktree_mitsake)
    pyo3 = os.environ.get("PYO3_PYTHON")
    if not pyo3:
        os.environ["PYO3_PYTHON"] = interpreter
    elif str(Path(pyo3).resolve()) != interpreter:
        raise M962IntegrityError(
            f"PYO3_PYTHON {pyo3} does not match interpreter {interpreter}"
        )
    return {
        "pythonpath": os.environ["PYTHONPATH"],
        "pyo3_python": os.environ["PYO3_PYTHON"],
        "python_executable": interpreter,
        "worktree_mitsake": worktree_mitsake,
    }


def load_ex043_from_worktree(mitsake_root: Path) -> Any:
    configure_worktree_runtime(mitsake_root)
    return importlib.import_module("scripts.ex043_macondo_panel")


def parse_wrapper_argv(argv: Sequence[str]) -> tuple[Path, list[str]]:
    parser = argparse.ArgumentParser(
        description="M-962 outcome-blind EX-043 runner (clean worktree imports only)",
    )
    parser.add_argument(
        "--isolated-worktree",
        type=Path,
        required=True,
        help="existing clean git worktree whose HEAD must be the frozen M-962 commit",
    )
    args, rest = parser.parse_known_args(list(argv))
    refuse_turn_jsonl_if_present(rest)
    return args.isolated_worktree, rest


def json_out_from_panel_argv(panel_argv: Sequence[str]) -> Path | None:
    for index, token in enumerate(panel_argv):
        if token == "--json-out" and index + 1 < len(panel_argv):
            return Path(panel_argv[index + 1])
        if token.startswith("--json-out="):
            return Path(token.split("=", 1)[1])
    return None


def interpreter_site_packages(interpreter: Path) -> Path:
    return interpreter.resolve().parent.parent / "Lib" / "site-packages"


def _path_is_under(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _require_installed_pyd(path: Path, site: Path, *, label: str) -> Path:
    if not path.is_file():
        raise M962IntegrityError(f"{label} is not a file: {path}")
    if path.suffix.lower() != ".pyd":
        raise M962IntegrityError(f"{label} must be a compiled .pyd, not {path.name}")
    resolved = path.resolve()
    if not _path_is_under(resolved, site):
        raise M962IntegrityError(
            f"{label} {resolved} is not from interpreter site-packages {site.resolve()}"
        )
    return resolved


def _unique_nested_pyd(package_dir: Path) -> Path:
    matches: list[Path] = []
    seen: set[Path] = set()
    for candidate in sorted(package_dir.glob("scrabble_native*.pyd")):
        if not candidate.is_file():
            continue
        resolved = candidate.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        matches.append(resolved)
    if not matches:
        raise M962IntegrityError(
            f"compiled scrabble_native .pyd missing next to {package_dir / '__init__.py'}"
        )
    if len(matches) != 1:
        raise M962IntegrityError(f"ambiguous compiled scrabble_native .pyd candidates: {matches}")
    return matches[0]


def resolve_native_extension(_mitsake_root: Path, interpreter: Path) -> Path:
    """Return the interpreter-installed compiled ``scrabble_native`` ``.pyd``.

    Package ``find_spec("scrabble_native")`` often points at ``__init__.py``.
    Hash the compiled submodule (``scrabble_native.scrabble_native``) instead.
    Fail closed on ``.py``, missing/ambiguous candidates, or a package that is
    not the configured interpreter's site-packages install.
    """
    site = interpreter_site_packages(interpreter)
    if not site.is_dir():
        raise M962IntegrityError(f"interpreter site-packages missing: {site}")

    loaded = sys.modules.get("scrabble_native.scrabble_native")
    if loaded is not None:
        loaded_file = getattr(loaded, "__file__", None)
        if not loaded_file:
            raise M962IntegrityError("loaded scrabble_native.scrabble_native has no __file__")
        return _require_installed_pyd(Path(loaded_file), site, label="loaded scrabble_native.scrabble_native")

    submodule_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if submodule_spec is not None and submodule_spec.origin:
        return _require_installed_pyd(
            Path(submodule_spec.origin),
            site,
            label="scrabble_native.scrabble_native origin",
        )

    package_spec = importlib.util.find_spec("scrabble_native")
    if package_spec is not None and package_spec.origin:
        origin = Path(package_spec.origin)
        if origin.suffix.lower() == ".pyd":
            return _require_installed_pyd(origin, site, label="scrabble_native origin")
        if origin.suffix.lower() == ".py":
            if not origin.is_file():
                raise M962IntegrityError(f"scrabble_native package origin missing: {origin}")
            if not _path_is_under(origin, site):
                raise M962IntegrityError(
                    f"scrabble_native package {origin.resolve()} is not from "
                    f"interpreter site-packages {site.resolve()}"
                )
            return _unique_nested_pyd(origin.parent)

    installed_pkg = site / "scrabble_native"
    if installed_pkg.is_dir():
        return _unique_nested_pyd(installed_pkg)
    raise M962IntegrityError("compiled scrabble_native .pyd not found in interpreter site-packages")


def hash_native_extension(path: Path) -> dict[str, str]:
    resolved = path.resolve()
    if not resolved.is_file() or resolved.suffix.lower() != ".pyd":
        raise M962IntegrityError(f"native extension must be an existing .pyd: {path}")
    return {
        "path": str(resolved),
        "sha256": sha256_file(resolved),
        "bytes": str(resolved.stat().st_size),
    }


def _optional_file_sha256(path_text: str | None) -> dict[str, str] | None:
    if not path_text:
        return None
    path = Path(path_text)
    if not path.is_file():
        return {"path": str(path), "sha256": "ABSENT"}
    return {
        "path": str(path.resolve()),
        "sha256": sha256_file(path),
        "bytes": str(path.stat().st_size),
    }


def _git_dirty(repo: Path) -> bool | None:
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return bool(result.stdout.strip())


def collect_provenance(
    *,
    worktree: Path,
    mitsake_root: Path,
    runtime: Mapping[str, str],
    native_extension: Mapping[str, str],
    panel_elapsed_seconds: float,
    panel_started_ns: int,
    panel_stopped_ns: int,
    process_time_started: float,
    process_time_stopped: float,
) -> dict[str, Any]:
    macondo_dir = os.environ.get("MACONDO_DIR")
    data_path = os.environ.get("MACONDO_DATA_PATH")
    kwg = None
    klv2 = os.environ.get("MITSAKE_NWL23_KLV2_PATH")
    if data_path:
        kwg = str(Path(data_path) / "lexica" / "gaddag" / "NWL23.kwg")
        if not klv2:
            klv2 = str(Path(data_path) / "lexica" / "gaddag" / "NWL23.klv2")
    macondo_exe = str(Path(macondo_dir) / "macondo.exe") if macondo_dir else None
    wrapper_path = Path(__file__).resolve()
    main_tree = wrapper_path.parents[2]
    return {
        "required_head": REQUIRED_HEAD,
        "worktree": str(worktree.resolve()),
        "worktree_head": REQUIRED_HEAD,
        "worktree_mitsake": runtime["worktree_mitsake"],
        "main_tree": str(main_tree),
        "main_tree_dirty": _git_dirty(main_tree),
        "python_executable": runtime["python_executable"],
        "pyo3_python": runtime["pyo3_python"],
        "pythonpath": runtime["pythonpath"],
        "native_extension": dict(native_extension),
        "macondo_exe": _optional_file_sha256(macondo_exe),
        "macondo_helper": _optional_file_sha256(os.environ.get("MACONDO_CGP_BOT_EXE")),
        "nwl23_kwg": _optional_file_sha256(kwg),
        "nwl23_klv2": _optional_file_sha256(klv2),
        "opponent_version": os.environ.get("EX043_OPPONENT_VERSION"),
        "workers": {
            "MITSAKE_SEARCH_PARALLEL_WORKERS": os.environ.get("MITSAKE_SEARCH_PARALLEL_WORKERS"),
            "MACONDO_BOT_SIM_THREADS": os.environ.get("MACONDO_BOT_SIM_THREADS"),
            "GOMAXPROCS": os.environ.get("GOMAXPROCS"),
            "MACONDO_BOT_DECISION_TIMEOUT_SEC": os.environ.get("MACONDO_BOT_DECISION_TIMEOUT_SEC"),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM"),
        },
        "process_clocks": {
            "panel_perf_counter_start_ns": panel_started_ns,
            "panel_perf_counter_stop_ns": panel_stopped_ns,
            "panel_elapsed_seconds": panel_elapsed_seconds,
            "process_time_start": process_time_started,
            "process_time_stop": process_time_stopped,
        },
        "wrapper_path": str(wrapper_path),
        "wrapper_sha256": sha256_file(wrapper_path),
        "mitsake_decision_wall_source": (
            "full_decision_wall_ms_total = sum of positive finite "
            "top-level full_decision_wall_ms_by_decision "
            "(search_agent_game_diagnostics via row.update)"
        ),
        "macondo_decision_wall_source": "macondo_bestplay_wall_ms_total from bestplay_elapsed_ns",
        "helper_wall_seconds_role": "IPC/watchdog accounting only; not Macondo thinking time",
    }


def attach_provenance_to_json(json_out: Path, provenance: Mapping[str, Any]) -> None:
    if not json_out.is_file():
        raise M962IntegrityError(f"panel JSON was not written: {json_out}")
    report = json.loads(json_out.read_text(encoding="utf-8"))
    if not isinstance(report, dict):
        raise M962IntegrityError("panel JSON is not an object")
    report["m962_provenance"] = dict(provenance)
    json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    worktree, panel_argv = parse_wrapper_argv(raw)
    mitsake_root = verify_isolated_worktree(worktree)
    runtime = configure_worktree_runtime(mitsake_root)
    json_out = json_out_from_panel_argv(panel_argv)
    native_before = hash_native_extension(
        resolve_native_extension(mitsake_root, Path(runtime["python_executable"]))
    )
    previous_cwd = Path.cwd()
    builtins.print = print_outcome_blind  # type: ignore[assignment]
    panel_started = time.perf_counter()
    process_started = time.process_time()
    started_ns = time.perf_counter_ns()
    rc = 1
    try:
        os.chdir(mitsake_root)
        panel = load_ex043_from_worktree(mitsake_root)
        panel.play_search_vs_macondo = wrap_play_search_vs_macondo(panel.play_search_vs_macondo)
        rc = int(panel.main(panel_argv))
    finally:
        builtins.print = _REAL_PRINT  # type: ignore[assignment]
        os.chdir(previous_cwd)
    stopped_ns = time.perf_counter_ns()
    native_after = hash_native_extension(
        resolve_native_extension(mitsake_root, Path(runtime["python_executable"]))
    )
    if native_after["path"] != native_before["path"] or native_after["sha256"] != native_before["sha256"]:
        raise M962IntegrityError(
            "native extension path/hash changed after panel; "
            f"before={native_before} after={native_after}"
        )
    if rc == 0 and json_out is not None:
        attach_provenance_to_json(
            json_out,
            collect_provenance(
                worktree=worktree,
                mitsake_root=mitsake_root,
                runtime=runtime,
                native_extension=native_before,
                panel_elapsed_seconds=time.perf_counter() - panel_started,
                panel_started_ns=started_ns,
                panel_stopped_ns=stopped_ns,
                process_time_started=process_started,
                process_time_stopped=time.process_time(),
            ),
        )
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
