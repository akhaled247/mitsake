"""Subprocess clients for Macondo moves on a CGP snapshot (Lua gen or CGP bot helper)."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import TypedDict

from .macondo_move import macondo_paren_word_to_dots

_GEN_LINE = re.compile(r"^\s*(\d+):\s+(\S+)\s+(\S+)")
_GEN_TABLE = re.compile(r"GEN_TABLE_START\s*(.*?)\s*GEN_TABLE_END", re.DOTALL)
_PLAYED_RE = re.compile(r"played\s+(\S+)\s+(\S+)\s+for", re.IGNORECASE)
_COMMIT_REF = re.compile(r"^#\d+$")
_METRICS_JSON_PREFIX = "METRICS_JSON:"
_MISSING = object()
_HELPER_OUTPUT_ENCODING = "utf-8"


def _decode_helper_output(raw: bytes | str | None) -> str:
    """Decode helper stdout/stderr without using the Windows ANSI code page."""
    if raw is None:
        return ""
    if isinstance(raw, str):
        return raw
    return raw.decode(_HELPER_OUTPUT_ENCODING, errors="replace")


def _helper_output_sha256(raw: bytes | str | None) -> str:
    """Hash captured helper bytes/text; None is treated as empty, never encoded."""
    if raw is None:
        payload = b""
    elif isinstance(raw, bytes):
        payload = raw
    else:
        payload = raw.encode(_HELPER_OUTPUT_ENCODING)
    return hashlib.sha256(payload).hexdigest()


class MacondoBestPlayMetrics(TypedDict):
    bestplay_elapsed_ns: int
    context_error: str
    details: str


class MacondoBestPlayTelemetryError(RuntimeError):
    """Helper stdout did not contain exactly one valid BestPlay METRICS_JSON record."""

    def __init__(self, message: str):
        super().__init__(message)
        self.helper_returncode: int | None = None
        self.helper_stdout_sha256: str | None = None
        self.helper_stderr_sha256: str | None = None
        self.helper_stdout_tail: str | None = None
        self.helper_stderr_tail: str | None = None

    def attach_process_result(self, result: subprocess.CompletedProcess[str]) -> None:
        """Retain bounded local diagnostics without leaking the temporary CGP path."""
        self.helper_returncode = int(result.returncode)
        stdout = _decode_helper_output(result.stdout)
        stderr = _decode_helper_output(result.stderr)
        stdout = re.sub(r"(?i)(?:[A-Z]:)?[/\\][^\s\"']+\.cgp", "<CGP_FILE>", stdout)
        stderr = re.sub(r"(?i)(?:[A-Z]:)?[/\\][^\s\"']+\.cgp", "<CGP_FILE>", stderr)
        self.helper_stdout_sha256 = _helper_output_sha256(result.stdout)
        self.helper_stderr_sha256 = _helper_output_sha256(result.stderr)
        self.helper_stdout_tail = stdout[-2000:]
        self.helper_stderr_tail = stderr[-4000:]


def _windows_process_times(handle: int) -> dict[str, float | int]:
    """Read exact lifecycle and CPU counters from a retained Windows process handle."""
    if os.name != "nt":
        raise RuntimeError("direct Macondo helper telemetry is supported only on Windows")

    import ctypes
    from ctypes import wintypes

    class FILETIME(ctypes.Structure):
        _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    get_times = kernel32.GetProcessTimes
    get_times.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME),
    ]
    get_times.restype = wintypes.BOOL
    created, exited, kernel, user = FILETIME(), FILETIME(), FILETIME(), FILETIME()
    if not get_times(handle, *[ctypes.byref(x) for x in (created, exited, kernel, user)]):
        raise ctypes.WinError(ctypes.get_last_error())

    def as_int(value: FILETIME) -> int:
        return (value.dwHighDateTime << 32) | value.dwLowDateTime

    return {
        "create_filetime_100ns": as_int(created),
        "exit_filetime_100ns": as_int(exited),
        "kernel_cpu_seconds": as_int(kernel) / 10_000_000,
        "user_cpu_seconds": as_int(user) / 10_000_000,
    }


def _append_helper_trace(path: str, record: dict[str, object]) -> None:
    """Append one JSONL invocation record without exposing helper inputs."""
    payload = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    flags = os.O_APPEND | os.O_CREAT | os.O_WRONLY
    fd = os.open(path, flags, 0o600)
    try:
        written = os.write(fd, payload)
        if written != len(payload):
            raise OSError(f"short helper telemetry write: {written}/{len(payload)}")
    finally:
        os.close(fd)


def _linux_process_cpu_seconds(pid: int) -> float:
    """Read a live child's user+system CPU seconds from procfs ticks."""
    stat = Path(f"/proc/{pid}/stat").read_text(encoding="ascii")
    fields = stat[stat.rfind(")") + 2 :].split()  # starts at process state (field 3)
    ticks = int(fields[11]) + int(fields[12])  # utime (14) + stime (15)
    return ticks / os.sysconf("SC_CLK_TCK")


def _filetime_100ns(unix_ns: int) -> int:
    """Convert Unix nanoseconds to the Windows FILETIME 100-ns epoch."""
    return 116_444_736_000_000_000 + unix_ns // 100


def _run_posix_traced_helper(
    command: list[str], *, cwd: Path, env: dict[str, str], timeout: float, trace_path: str,
    cpu_limit_seconds: float | None,
) -> subprocess.CompletedProcess[str]:
    """Use wait4 rusage so each Linux helper gets exact, isolated CPU counters."""
    if not hasattr(os, "wait4"):
        raise RuntimeError("POSIX helper telemetry requires wait4")
    if cpu_limit_seconds is not None and (cpu_limit_seconds <= 0 or not Path("/proc/self/stat").exists()):
        raise ValueError("a positive CPU limit requires Linux procfs telemetry")

    started_ns = time.perf_counter_ns()
    created_filetime = _filetime_100ns(time.time_ns())
    timed_out = False
    cpu_limit_fired = False
    stdout = stderr = ""
    rusage = None
    process: subprocess.Popen[bytes] | None = None
    with tempfile.TemporaryFile(mode="w+b") as out_file, tempfile.TemporaryFile(mode="w+b") as err_file:
        process = subprocess.Popen(command, cwd=cwd, env=env, stdout=out_file, stderr=err_file)
        deadline = time.monotonic() + timeout
        try:
            while True:
                try:
                    waited_pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                except InterruptedError:
                    continue
                if waited_pid == process.pid:
                    rusage = usage
                    process.returncode = os.waitstatus_to_exitcode(status)
                    break

                try:
                    child_cpu = _linux_process_cpu_seconds(process.pid) if cpu_limit_seconds is not None else 0.0
                except FileNotFoundError:
                    # The target exited between wait4(WNOHANG) and procfs sampling; reap it next pass.
                    continue
                if cpu_limit_seconds is not None and child_cpu >= cpu_limit_seconds:
                    try:
                        process.kill()
                    except ProcessLookupError:
                        continue
                    cpu_limit_fired = True
                elif time.monotonic() >= deadline:
                    try:
                        process.kill()
                    except ProcessLookupError:
                        continue
                    timed_out = True
                time.sleep(0.01)
        except BaseException:
            if process.returncode is None:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
                while True:
                    try:
                        waited_pid, status, rusage = os.wait4(process.pid, 0)
                        if waited_pid == process.pid:
                            process.returncode = os.waitstatus_to_exitcode(status)
                            break
                    except InterruptedError:
                        continue
            raise
        finally:
            ended_ns = time.perf_counter_ns()
            exited_filetime = _filetime_100ns(time.time_ns())
            out_file.seek(0)
            err_file.seek(0)
            stdout_raw = out_file.read()
            stderr_raw = err_file.read()
            stdout = _decode_helper_output(stdout_raw)
            stderr = _decode_helper_output(stderr_raw)
            if rusage is not None:
                _append_helper_trace(
                    trace_path,
                    {
                        "pid": process.pid,
                        "executable": command[0],
                        "started_monotonic_ns": started_ns,
                        "ended_monotonic_ns": ended_ns,
                        "wall_seconds": (ended_ns - started_ns) / 1_000_000_000,
                        "returncode": process.returncode,
                        "timed_out": timed_out,
                        "cpu_limit_fired": cpu_limit_fired,
                        "stdout_sha256": _helper_output_sha256(stdout),
                        "stderr_sha256": _helper_output_sha256(stderr),
                        "create_filetime_100ns": created_filetime,
                        "exit_filetime_100ns": exited_filetime,
                        "kernel_cpu_seconds": rusage.ru_stime,
                        "user_cpu_seconds": rusage.ru_utime,
                    },
                )

    if timed_out:
        raise subprocess.TimeoutExpired(command, timeout, output=stdout, stderr=stderr)
    return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)


def _run_traced_helper(
    command: list[str], *, cwd: Path, env: dict[str, str], timeout: float, trace_path: str,
    cpu_limit_seconds: float | None = None,
) -> subprocess.CompletedProcess[str]:
    """`subprocess.run`-equivalent helper launch with retained-handle telemetry."""
    if os.name != "nt":
        return _run_posix_traced_helper(
            command,
            cwd=cwd,
            env=env,
            timeout=timeout,
            trace_path=trace_path,
            cpu_limit_seconds=cpu_limit_seconds,
        )
    started_ns = time.perf_counter_ns()
    timed_out = False
    cpu_limit_fired = threading.Event()
    stop_monitor = threading.Event()
    stdout = stderr = None
    monitor_errors: list[BaseException] = []
    if cpu_limit_seconds is not None and cpu_limit_seconds <= 0:
        raise ValueError("helper CPU limit must be positive")
    with subprocess.Popen(
        command,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding=_HELPER_OUTPUT_ENCODING,
        errors="replace",
    ) as process:
        monitor = None
        if cpu_limit_seconds is not None:
            def watch_cpu() -> None:
                try:
                    while not stop_monitor.wait(0.02):
                        if process.poll() is not None:
                            return
                        times = _windows_process_times(process._handle)
                        cpu = times["kernel_cpu_seconds"] + times["user_cpu_seconds"]
                        if cpu >= cpu_limit_seconds and process.poll() is None:
                            try:
                                process.kill()
                            except OSError:
                                if process.poll() is None:
                                    raise
                            cpu_limit_fired.set()
                            return
                except BaseException as exc:
                    monitor_errors.append(exc)
                    if process.poll() is None:
                        process.kill()

            monitor = threading.Thread(target=watch_cpu, name="macondo-helper-cpu-watch", daemon=True)
            monitor.start()
        try:
            stdout, stderr = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            process.kill()
            stdout, stderr = process.communicate()
            stdout = _decode_helper_output(stdout)
            stderr = _decode_helper_output(stderr)
            raise subprocess.TimeoutExpired(
                process.args, timeout, output=stdout, stderr=stderr
            ) from exc
        finally:
            stop_monitor.set()
            if monitor is not None:
                monitor.join()
            ended_ns = time.perf_counter_ns()
            process_times = _windows_process_times(process._handle)
            stdout = _decode_helper_output(stdout)
            stderr = _decode_helper_output(stderr)
            _append_helper_trace(
                trace_path,
                {
                    "pid": process.pid,
                    "executable": command[0],
                    "started_monotonic_ns": started_ns,
                    "ended_monotonic_ns": ended_ns,
                    "wall_seconds": (ended_ns - started_ns) / 1_000_000_000,
                    "returncode": process.returncode,
                    "timed_out": timed_out,
                    "cpu_limit_fired": cpu_limit_fired.is_set(),
                    "stdout_sha256": _helper_output_sha256(stdout),
                    "stderr_sha256": _helper_output_sha256(stderr),
                    **process_times,
                },
            )
            if monitor_errors:
                raise RuntimeError("Macondo helper CPU monitor failed") from monitor_errors[0]
    return subprocess.CompletedProcess(command, process.returncode, stdout or "", stderr or "")


def _subprocess_failure_message(result: subprocess.CompletedProcess[str], *, cwd: Path) -> str:
    """Retain actionable diagnostics when a Macondo process exits without output."""
    command = " ".join(str(part) for part in result.args)
    stdout = (result.stdout or "")[-2000:]
    stderr = (result.stderr or "")[-2000:]
    return (
        f"Macondo subprocess exited with code {result.returncode}; cwd={cwd}; "
        f"command={command!r}; stdout_tail={stdout!r}; stderr_tail={stderr!r}"
    )


def derive_macondo_bot_seed(master_seed: str, cgp: str) -> str:
    """Derive a deterministic 32-byte helper seed for one canonical CGP state."""
    try:
        master = bytes.fromhex(master_seed)
    except ValueError as exc:
        raise ValueError("MACONDO_BOT_MASTER_SEED must be 64 hexadecimal characters") from exc
    if len(master) != 32:
        raise ValueError("MACONDO_BOT_MASTER_SEED must be 64 hexadecimal characters")
    material = b"mitsake-macondo-cgp-seed-v1\0" + master + b"\0" + cgp.strip().encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def parse_gen_candidates(gen_text: str, *, limit: int = 10) -> list[str]:
    plays: list[str] = []
    for line in gen_text.splitlines():
        match = _GEN_LINE.match(line)
        if not match:
            continue
        coord, word_token = match.group(2), match.group(3)
        upper_coord = coord.upper()
        if upper_coord.startswith("(") and "EXCH" in upper_coord.upper():
            plays.append(_normalize_exchange_token(coord, word_token))
        elif upper_coord.startswith("EXCH"):
            plays.append(f"{coord} {word_token}".strip())
        elif word_token.upper() in {"PASS", "PAS"} or upper_coord in {"PASS", "PAS"}:
            plays.append("PASS")
        else:
            word = macondo_paren_word_to_dots(word_token)
            plays.append(f"{coord} {word}")
        if len(plays) >= limit:
            break
    if not plays:
        raise RuntimeError(f"no plays in macondo gen output: {gen_text[:200]!r}")
    return plays


def _normalize_exchange_token(coord: str, word_token: str) -> str:
    letters = "".join(ch for ch in f"{coord} {word_token}" if ch.isalpha())
    # Strip EXCH prefix letters from coord if present
    for prefix in ("exchange", "exch"):
        if letters.upper().startswith(prefix.upper()):
            letters = letters[len(prefix) :]
            break
    return f"EXCH {letters}"


def macondo_gen_from_cgp(
    cgp: str,
    *,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path,
    gen_limit: int = 30,
    timeout: float = 180.0,
) -> list[str]:
    """Ranked gen lines from a CGP snapshot (lexicon embedded in CGP)."""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    env["GEN_LIMIT"] = str(gen_limit)
    lua_resolved = lua_script.resolve()
    try:
        result = subprocess.run(
            [str(macondo_exe), f"script {lua_resolved.as_posix()}"],
            cwd=macondo_cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding=_HELPER_OUTPUT_ENCODING,
            errors="replace",
            timeout=timeout,
        )
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    if result.returncode != 0:
        raise RuntimeError(_subprocess_failure_message(result, cwd=macondo_cwd))
    combined = _decode_helper_output(result.stdout) + _decode_helper_output(result.stderr)
    table_match = _GEN_TABLE.search(combined)
    if not table_match:
        raise RuntimeError(f"macondo gen missing table: {combined[-1500:]}")
    return parse_gen_candidates(table_match.group(1), limit=gen_limit)


def macondo_hasty_play(
    cgp: str,
    *,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path,
    timeout: float = 180.0,
) -> list[str]:
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    try:
        result = subprocess.run(
            [str(macondo_exe), f"script {lua_script.as_posix()}"],
            cwd=macondo_cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding=_HELPER_OUTPUT_ENCODING,
            errors="replace",
            timeout=timeout,
        )
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    if result.returncode != 0:
        raise RuntimeError(_subprocess_failure_message(result, cwd=macondo_cwd))
    combined = _decode_helper_output(result.stdout) + _decode_helper_output(result.stderr)
    table_match = _GEN_TABLE.search(combined)
    if table_match:
        try:
            return parse_gen_candidates(table_match.group(1), limit=10)
        except RuntimeError:
            pass
    for line in combined.splitlines():
        if line.strip().startswith("COMMIT:"):
            payload = line.split("COMMIT:", 1)[1].strip()
            if payload and not _COMMIT_REF.match(payload):
                return _commit_payload_to_plays(payload)
        if "PLAY:" in line:
            payload = line.split("PLAY:", 1)[1].strip()
            parts = payload.split(maxsplit=1)
            if len(parts) == 2:
                coord, word = parts[0], macondo_paren_word_to_dots(parts[1])
                return [f"{coord} {word}"]
    match = _PLAYED_RE.search(combined)
    if match:
        coord, word = match.group(1), macondo_paren_word_to_dots(match.group(2))
        return [f"{coord} {word}"]
    try:
        return parse_gen_candidates(combined, limit=10)
    except RuntimeError:
        pass
    raise RuntimeError(f"macondo script missing move: {combined[-1500:]}")


def normalize_bot_short_description(desc: str) -> str:
    """Map Macondo ``move.ShortDescription`` to ``parse_macondo_play_line`` tokens."""
    text = desc.strip()
    upper = text.upper()
    if upper in {"(PASS)", "PASS"}:
        return "PASS"
    if upper.startswith("(EXCH "):
        inner = text[6:].rstrip(")")
        return f"EXCH {inner}"
    return text.strip()


def _plays_from_helper_stdout(combined: str) -> list[str]:
    for line in combined.splitlines():
        if line.strip().startswith("PLAY:"):
            payload = line.split("PLAY:", 1)[1].strip()
            return [normalize_bot_short_description(payload)]
    raise RuntimeError(f"macondo-cgp-bot missing PLAY line: {combined[-1500:]}")


def parse_macondo_bestplay_metrics(stdout: str) -> MacondoBestPlayMetrics:
    """Parse exactly one context-bound helper ``METRICS_JSON`` record from stdout."""
    payloads: list[str] = []
    for line in stdout.splitlines():
        text = line.strip()
        if text.startswith(_METRICS_JSON_PREFIX):
            payloads.append(text[len(_METRICS_JSON_PREFIX) :])
    if len(payloads) != 1:
        raise MacondoBestPlayTelemetryError(
            "expected exactly one METRICS_JSON record on helper stdout"
        )
    try:
        record = json.loads(payloads[0])
    except json.JSONDecodeError as exc:
        raise MacondoBestPlayTelemetryError("malformed METRICS_JSON") from exc
    if not isinstance(record, dict):
        raise MacondoBestPlayTelemetryError("malformed METRICS_JSON")
    elapsed_ns = record.get("bestplay_elapsed_ns", _MISSING)
    context_error = record.get("context_error", _MISSING)
    details = record.get("details", "")
    if elapsed_ns is _MISSING or context_error is _MISSING:
        raise MacondoBestPlayTelemetryError("METRICS_JSON missing required fields")
    if isinstance(elapsed_ns, bool) or not isinstance(elapsed_ns, int) or elapsed_ns < 0:
        raise MacondoBestPlayTelemetryError(
            "bestplay_elapsed_ns must be a nonnegative integer"
        )
    if not isinstance(context_error, str):
        raise MacondoBestPlayTelemetryError("context_error must be a string")
    if not isinstance(details, str):
        raise MacondoBestPlayTelemetryError("details must be a string")
    return {
        "bestplay_elapsed_ns": elapsed_ns,
        "context_error": context_error,
        "details": details,
    }


def macondo_bot_play(
    cgp: str,
    *,
    bot_code: str,
    cgp_bot_exe: Path,
    macondo_data_dir: Path,
    timeout: float = 180.0,
    on_bestplay_metrics: Callable[[MacondoBestPlayMetrics], None] | None = None,
) -> list[str]:
    """Invoke ``macondo-cgp-bot`` (BestPlay for ``bot_code`` on CGP).

    Default return is ``list[str]`` plays. When ``on_bestplay_metrics`` is set,
    stdout must contain exactly one valid ``METRICS_JSON`` record; invalid
    telemetry is raised and is never estimated from helper wall time.
    """
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    env["MACONDO_BOT_CODE"] = bot_code
    data_root = str(Path(macondo_data_dir).resolve())
    env["MACONDO_DIR"] = data_root
    env["MACONDO_DATA_PATH"] = str(Path(macondo_data_dir).resolve() / "data")
    env["MACONDO_BOT_TIMEOUT_SEC"] = str(int(timeout))
    if on_bestplay_metrics is not None:
        env["MACONDO_BOT_BESTPLAY_METRICS_JSON"] = "1"
    else:
        env.pop("MACONDO_BOT_BESTPLAY_METRICS_JSON", None)
    helper_trace_path = env.pop("MITSAKE_MACONDO_HELPER_TRACE_JSONL", None)
    cpu_limit_value = env.pop("MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC", None)
    helper_cpu_limit = float(cpu_limit_value) if cpu_limit_value is not None else None
    master_seed = env.pop("MACONDO_BOT_MASTER_SEED", None)
    if master_seed is not None:
        env["MACONDO_BOT_SEED"] = derive_macondo_bot_seed(master_seed, cgp)
    try:
        command = [str(cgp_bot_exe)]
        if helper_trace_path:
            result = _run_traced_helper(
                command,
                cwd=macondo_data_dir,
                env=env,
                timeout=timeout,
                trace_path=helper_trace_path,
                cpu_limit_seconds=helper_cpu_limit,
            )
        else:
            result = subprocess.run(
                command,
                cwd=macondo_data_dir,
                env=env,
                capture_output=True,
                text=True,
                encoding=_HELPER_OUTPUT_ENCODING,
                errors="replace",
                timeout=timeout,
            )
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    combined = _decode_helper_output(result.stdout) + _decode_helper_output(result.stderr)
    metrics = None
    if on_bestplay_metrics is not None:
        try:
            metrics = parse_macondo_bestplay_metrics(_decode_helper_output(result.stdout))
        except MacondoBestPlayTelemetryError as exc:
            exc.attach_process_result(result)
            raise
        # The pinned helper writes metrics before returning a BestPlay error.
        # Preserve that provenance (notably exact-endgame deadline failures)
        # before propagating a nonzero exit; it never turns the error into a move.
        on_bestplay_metrics(metrics)
    if result.returncode != 0:
        raise RuntimeError(_subprocess_failure_message(result, cwd=macondo_data_dir))
    plays = _plays_from_helper_stdout(combined)
    return plays


def default_cgp_bot_exe(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    helper_dir = root / ".tools"
    windows_helper = helper_dir / "macondo-cgp-bot.exe"
    linux_helper = helper_dir / "macondo-cgp-bot-linux"
    if sys.platform.startswith("linux") and linux_helper.is_file():
        return linux_helper
    return windows_helper


def _commit_payload_to_plays(payload: str) -> list[str]:
    text = payload.strip()
    upper = text.upper()
    if upper in {"PASS", "PAS"} or upper.startswith("PASS "):
        return ["PASS"]
    if upper.startswith("EXCH") or upper.startswith("(EXCH"):
        return [text]
    parts = text.split(maxsplit=1)
    if len(parts) == 2:
        coord, word = parts[0], macondo_paren_word_to_dots(parts[1])
        return [f"{coord} {word}"]
    return [text]
