"""PerfView 4.0.2 ETW CPU sampling feasibility for native generate_plays_best.

Uses the same frozen M-951 independent_sampling mid-bag public turns as
`_run_m951_movegen_call_profile.py`, diagnostic RNG seed 0 (unused by
best_play; recorded as metadata only). Calls the existing release
`scrabble_native.best_play` binding, which is the production
`generate_plays_best` path.

Does not write vault, profile, or other pre-existing files. Orchestrator
outputs stay in a unique subdirectory of %TEMP%. Do not execute the
existing `_run_m951_movegen_call_profile.py` helper (it overwrites its
fixed artifacts). No games, Macondo, official seeds, or benchmarks.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITSAKE = REPO / "mitsake"
VENV_PYTHON = MITSAKE / ".venv" / "Scripts" / "python.exe"
DEFAULT_PERFVIEW = Path(r"C:\Users\abdul\AppData\Local\Temp\PerfView-Microsoft-4.0.2.exe")
RELEASE_PDB = MITSAKE / "scrabble_native" / "target" / "release" / "scrabble_native.pdb"
NATIVE_SRC = MITSAKE / "scrabble_native" / "src"
M951_TRACES = (
    REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-951"
)
CSV_HEADER = ["Name", "Exc", "Exc%", "Inc", "Inc%", "Fold", "First", "Last"]
PERFVIEW_DONE_SUCCESS_PATTERN = r"\[DONE \d{1,2}:\d{2}:\d{2} SUCCESS:"
DIAGNOSTIC_SEED = 0
POSITION_COUNT = 20
DEFAULT_WARMUP_PASSES = 1
DEFAULT_RECORDED_PASSES = 80
CPU_SAMPLE_MSEC = 1.0
CAPTURE_CAP_SEC = 45
PERFVIEW_RUN_TIMEOUT_SEC = 120
CSV_TIMEOUT_SEC = 180
WORKLOAD_TIMEOUT_SEC = 90
ELEVATED_HELPER_SLACK_SEC = 30
ELEVATED_PARENT_TIMEOUT_SEC = (
    PERFVIEW_RUN_TIMEOUT_SEC + CSV_TIMEOUT_SEC + ELEVATED_HELPER_SLACK_SEC
)

MOVEGEN_LINE_RE = re.compile(
    r"movegen.rs(?:\s*[:@#\(\)!]\s*|\s+)(\d+)",
    re.IGNORECASE,
)
UNRESOLVED_RE = re.compile(
    r"(?:\?[!?]?\??\b)|(?:!\?$)|(?:!0x[0-9a-fA-F]+)|(?:^0x[0-9a-fA-F]+$)|BrokenPdb",
    re.IGNORECASE,
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Diagnostic-only PerfView ETW CPU-sample smoke for Mitsake native "
            "movegen on frozen M951 public turns. Writes only under a unique "
            "%TEMP% directory. Does not modify engine defaults or existing artifacts."
        )
    )
    parser.add_argument(
        "--mode",
        choices=("orchestrate", "workload"),
        default="orchestrate",
        help="orchestrate: capture+convert+analyze (default). workload: child loop.",
    )
    parser.add_argument(
        "--summary-path",
        default="",
        help="Workload JSON path (required for --mode workload).",
    )
    parser.add_argument(
        "--perfview",
        default=str(DEFAULT_PERFVIEW),
        help="Signed PerfView executable path.",
    )
    parser.add_argument(
        "--warmup-passes",
        type=int,
        default=DEFAULT_WARMUP_PASSES,
        help="Unrecorded generate_plays_best passes over the frozen positions.",
    )
    parser.add_argument(
        "--recorded-passes",
        type=int,
        default=DEFAULT_RECORDED_PASSES,
        help="Recorded generate_plays_best passes (same order both arms).",
    )
    parser.add_argument(
        "--cpu-sample-msec",
        type=float,
        default=CPU_SAMPLE_MSEC,
        help="PerfView /CpuSampleMSec (must be <= 1).",
    )
    return parser


def _require_rust_env() -> None:
    if os.environ.get("SCRABBLE_ENGINE") != "rust":
        raise RuntimeError("Set SCRABBLE_ENGINE=rust before running this diagnostic")


def _load_packed_positions() -> list[tuple[bytes, list[int], list[int]]]:
    """Load frozen M951 mid-bag public turns; return packed native args only."""
    sys.path.insert(0, str(MITSAKE))
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import (
        _ensure_trie,
        _rack_counts,
        pack_board_cells,
        pack_cross_masks,
    )
    from scripts.m312_posterior_phase_audit import _view

    paths = sorted(M951_TRACES.glob("data/*/independent_sampling/turns.jsonl"))
    if len(paths) != POSITION_COUNT:
        raise ValueError(
            f"Expected {POSITION_COUNT} completed control traces, got {len(paths)}"
        )
    lexicon = get_cached_lexicon(MITSAKE / "lexicons/nwl23.txt")
    _ensure_trie(lexicon)
    packed: list[tuple[bytes, list[int], list[int]]] = []
    for path in paths:
        turns = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        eligible = [
            raw
            for raw in turns
            if raw["player"] == raw["search_seat"]
            and raw["turn_index"] > 0
            and raw["bag_count_before"] >= 7
        ]
        if not eligible:
            raise RuntimeError(f"no eligible mid-bag public turn in trace index {len(packed)}")
        row = eligible[len(eligible) // 2]
        row = dict(row)
        row["consecutive_zeros_before"] = row["public_view_before"]["consecutive_zeros"]
        view = _view(row, lexicon)
        packed.append(
            (
                pack_board_cells(view.board),
                list(_rack_counts(view.rack)),
                pack_cross_masks(view.board, lexicon),
            )
        )
    if len(packed) != POSITION_COUNT:
        raise RuntimeError(f"packed position count {len(packed)} != {POSITION_COUNT}")
    return packed


def _play_count(packed: tuple[bytes, list[int], list[int]]) -> int:
    import scrabble_native

    board, rack_counts, cross_masks = packed
    result = scrabble_native.best_play(board, rack_counts, cross_masks)
    if result is None:
        return 0
    return int(result[-1])


def _write_summary(path: Path, payload: dict) -> None:
    """Write summary JSON. Pre-created files are truncated in place (r+), not replaced.

    Path.write_text uses mode 'w' (CREATE_ALWAYS on Windows), which would replace a
    user-owned pre-created file with an elevated ACL after PerfView /run.
    """
    text = json.dumps(payload, ensure_ascii=True) + "\n"
    if path.is_file():
        with path.open("r+", encoding="utf-8", newline="\n") as handle:
            handle.seek(0)
            handle.write(text)
            handle.truncate()
        return
    path.write_text(text, encoding="utf-8")


def _run_workload(summary_path: Path, warmup_passes: int, recorded_passes: int) -> None:
    os.chdir(MITSAKE)
    _require_rust_env()
    if warmup_passes < 0 or recorded_passes < 1:
        raise ValueError("warmup_passes >= 0 and recorded_passes >= 1 required")
    packed = _load_packed_positions()
    for _ in range(warmup_passes):
        for item in packed:
            _play_count(item)
    counts: list[int] = []
    t0 = time.perf_counter()
    for _ in range(recorded_passes):
        for item in packed:
            counts.append(_play_count(item))
    elapsed_s = time.perf_counter() - t0
    expected = POSITION_COUNT * recorded_passes
    if len(counts) != expected:
        raise RuntimeError(f"action-count length {len(counts)} != {expected}")
    payload = {
        "status": "ok",
        "diagnostic_rng_seed": DIAGNOSTIC_SEED,
        "position_count": POSITION_COUNT,
        "warmup_passes": warmup_passes,
        "recorded_passes": recorded_passes,
        "call_count": len(counts),
        "action_count_sum": int(sum(counts)),
        "action_counts": counts,
        "recorded_loop_s": elapsed_s,
        "scrabble_engine": os.environ.get("SCRABBLE_ENGINE"),
        "cwd": os.getcwd(),
        "native_module": getattr(__import__("scrabble_native"), "__file__", None),
    }
    _write_summary(summary_path, payload)
    print(f"WORKLOAD_SUMMARY={summary_path}", flush=True)


def _run_checked(
    argv: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout_s: int,
    log_path: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    try:
        completed = subprocess.run(
            argv,
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"subprocess timeout after {timeout_s}s: {argv[:4]}") from exc
    if log_path is not None:
        log_path.write_text(
            "argv="
            + json.dumps(argv)
            + "\nreturncode="
            + str(completed.returncode)
            + "\n--- stdout ---\n"
            + (completed.stdout or "")
            + "\n--- stderr ---\n"
            + (completed.stderr or "")
            + "\n",
            encoding="utf-8",
        )
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "")[-2000:]
        raise RuntimeError(f"command failed rc={completed.returncode}: {argv[:6]} :: {tail}")
    return completed


def _load_summary(path: Path) -> dict:
    if not path.is_file():
        raise RuntimeError(f"missing workload summary {path}")
    try:
        raw = path.read_text(encoding="utf-8")
    except PermissionError as exc:
        raise RuntimeError(
            f"workload summary unreadable (elevated ACL?): {path}"
        ) from exc
    data = json.loads(raw)
    if data.get("status") != "ok":
        raise RuntimeError(f"workload summary not ok: {path}")
    required = (
        "call_count",
        "action_count_sum",
        "action_counts",
        "recorded_loop_s",
        "position_count",
        "recorded_passes",
        "warmup_passes",
    )
    missing = [key for key in required if key not in data]
    if missing:
        raise RuntimeError(f"workload summary missing fields {missing}")
    return data


def _compare_parity(unsampled: dict, sampled: dict) -> dict:
    same_shape = (
        unsampled["position_count"] == sampled["position_count"]
        and unsampled["recorded_passes"] == sampled["recorded_passes"]
        and unsampled["warmup_passes"] == sampled["warmup_passes"]
        and unsampled["call_count"] == sampled["call_count"]
    )
    counts_equal = unsampled["action_counts"] == sampled["action_counts"]
    return {
        "shape_parity": bool(same_shape),
        "action_count_sum_unsampled": int(unsampled["action_count_sum"]),
        "action_count_sum_sampled": int(sampled["action_count_sum"]),
        "action_count_sequence_parity": bool(counts_equal),
        "parity_ok": bool(same_shape and counts_equal),
    }


def _csv_path_for_etl(etl: Path) -> Path:
    return etl.with_name(etl.stem + ".perfView.csv")


def _analyze_csv(csv_path: Path) -> dict:
    if not csv_path.is_file():
        raise RuntimeError(f"CSV not created: {csv_path}")
    try:
        handle = csv_path.open("r", encoding="utf-8", errors="replace", newline="")
    except PermissionError as exc:
        raise RuntimeError(f"CSV unreadable (elevated ACL?): {csv_path}") from exc
    with handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise RuntimeError("CSV is empty") from exc
        if header != CSV_HEADER:
            raise RuntimeError(f"unexpected CSV header {header!r}; expected {CSV_HEADER}")
        rows = list(reader)
    if not rows:
        raise RuntimeError("CSV has header but no sample rows")

    sample_count = 0.0
    unresolved_exc = 0.0
    unresolved_names = 0
    pdb_hits: list[str] = []
    rust_hits: list[str] = []
    movegen_file_hits: list[str] = []
    movegen_line_hits: list[tuple[str, int]] = []
    native_module_hits: list[str] = []

    for row in rows:
        if len(row) < len(CSV_HEADER):
            raise RuntimeError("CSV row has too few columns")
        name = row[0]
        try:
            exclusive = float(row[1])
        except ValueError as exc:
            raise RuntimeError(f"CSV Exc is not numeric: {row[1]!r}") from exc
        sample_count += exclusive
        lower = name.lower()
        if UNRESOLVED_RE.search(name) or lower.endswith("!?"):
            unresolved_exc += exclusive
            unresolved_names += 1
        if "scrabble_native.pdb" in lower:
            if len(pdb_hits) < 8:
                pdb_hits.append(name)
        if "scrabble_native" in lower:
            if len(native_module_hits) < 8:
                native_module_hits.append(name)
        if (
            "generate_plays_best" in lower
            or "scrabble_native::" in lower
            or "movegen::" in lower
        ):
            if len(rust_hits) < 8:
                rust_hits.append(name)
        if "movegen.rs" in lower:
            if len(movegen_file_hits) < 8:
                movegen_file_hits.append(name)
            match = MOVEGEN_LINE_RE.search(name)
            if match:
                movegen_line_hits.append((name, int(match.group(1))))

    file_present = bool(movegen_file_hits)
    line_present = bool(movegen_line_hits)
    return {
        "csv_header": CSV_HEADER,
        "csv_row_count": len(rows),
        "exclusive_sample_sum": sample_count,
        "unresolved_native_ip_rows": unresolved_names,
        "unresolved_native_ip_exclusive_sum": unresolved_exc,
        "scrabble_native_pdb_in_frames": bool(pdb_hits),
        "scrabble_native_module_in_frames": bool(native_module_hits),
        "rust_symbol_in_frames": bool(rust_hits),
        "movegen_rs_in_frames": file_present,
        "movegen_rs_line_in_frames": line_present,
        "feasibility_file_line": bool(file_present and line_present),
        "evidence": {
            "pdb_frame_examples": pdb_hits,
            "module_frame_examples": native_module_hits,
            "rust_symbol_examples": rust_hits,
            "movegen_file_examples": movegen_file_hits,
            "movegen_line_examples": [
                {"name": name, "line": line} for name, line in movegen_line_hits[:8]
            ],
        },
    }


def _precreate_file(path: Path, initial: str = "") -> None:
    path.write_text(initial, encoding="utf-8")


def _ps_single_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _win_argv_quote(value: str) -> str:
    """Quote one Windows process argument with double quotes (CommandLineToArgvW)."""
    parts: list[str] = ['"']
    pending_slashes = 0
    for char in value:
        if char == "\\":
            pending_slashes += 1
            continue
        if char == '"':
            parts.append("\\" * (pending_slashes * 2 + 1))
            parts.append('"')
            pending_slashes = 0
            continue
        if pending_slashes:
            parts.append("\\" * pending_slashes)
            pending_slashes = 0
        parts.append(char)
    parts.append("\\" * (pending_slashes * 2))
    parts.append('"')
    return "".join(parts)


def _read_inspectable(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except PermissionError:
        return f"<unreadable PermissionError: {path}>"
    except OSError as exc:
        return f"<unreadable {type(exc).__name__}: {path}: {exc}>"


def _format_inspect_body(path: Path, body: str) -> str:
    """Avoid dumping workload action_counts arrays in failure diagnostics."""
    name = path.name.lower()
    looks_summary = name.endswith("summary.json") or path.suffix.lower() == ".json"
    if looks_summary and (
        "action_counts" in body or name.endswith("summary.json")
    ):
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return "<unparseable summary JSON; action_counts omitted>"
        if isinstance(data, dict):
            slim = {
                "status": data.get("status"),
                "call_count": data.get("call_count"),
                "recorded_loop_s": data.get("recorded_loop_s"),
            }
            return json.dumps(slim, ensure_ascii=True)
    return body


def _diagnostic_tail(paths: list[Path], limit: int = 4000) -> str:
    parts: list[str] = []
    for path in paths:
        body = _format_inspect_body(path, _read_inspectable(path))
        parts.append(f"===== {path.name} =====\n{body}")
    text = "\n".join(parts)
    if len(text) <= limit:
        return text
    return text[-limit:]


def _write_elevated_helper(path: Path, *, quoted: dict[str, str]) -> None:
    # Paths are already PowerShell single-quoted literals.
    script = f"""$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding $false
$statusPath = {quoted['status']}
$helperLog = {quoted['helper_log']}
$runLogUser = {quoted['run_log']}
$csvLogUser = {quoted['csv_log']}
$runLogElevated = {quoted['run_log_elevated']}
$csvLogElevated = {quoted['csv_log_elevated']}
$perfview = {quoted['perfview']}
$python = {quoted['python']}
$scriptPath = {quoted['script']}
$cwd = {quoted['cwd']}
$etl = {quoted['etl']}
$sampledSummary = {quoted['sampled_summary']}
$metricsPath = {quoted['metrics']}
$intermediateCsv = {quoted['intermediate_csv']}
$finalCsv = {quoted['final_csv']}
$pdbDir = {quoted['pdb_dir']}
$srcDir = {quoted['src_dir']}
$cpuSampleMsec = {quoted['cpu_sample_msec']}
$maxCollectSec = {quoted['max_collect_sec']}
$runTimeoutMs = {quoted['run_timeout_ms']}
$csvTimeoutMs = {quoted['csv_timeout_ms']}
$captureCapSlackSec = {quoted['capture_cap_slack_sec']}
$warmupPasses = {quoted['warmup_passes']}
$recordedPasses = {quoted['recorded_passes']}
$doneSuccessPattern = {quoted['done_success_pattern']}

function Write-HelperLog([string]$msg) {{
    $line = '[{{0}}] {{1}}' -f ([datetime]::UtcNow.ToString('o')), $msg
    $fs = New-Object System.IO.FileStream($helperLog, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Write, [System.IO.FileShare]::ReadWrite)
    try {{
        $null = $fs.Seek(0, [System.IO.SeekOrigin]::End)
        $bytes = $utf8.GetBytes($line + [Environment]::NewLine)
        $fs.Write($bytes, 0, $bytes.Length)
        $fs.Flush()
    }} finally {{
        $fs.Dispose()
    }}
}}

function Write-Status([string]$text) {{
    $fs = New-Object System.IO.FileStream($statusPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Write, [System.IO.FileShare]::ReadWrite)
    try {{
        $fs.SetLength(0)
        $bytes = $utf8.GetBytes($text.Trim() + [Environment]::NewLine)
        $fs.Write($bytes, 0, $bytes.Length)
        $fs.Flush()
    }} finally {{
        $fs.Dispose()
    }}
}}

function Write-ExistingText([string]$dest, [string]$text) {{
    $fs = New-Object System.IO.FileStream($dest, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Write, [System.IO.FileShare]::ReadWrite)
    try {{
        $fs.SetLength(0)
        $bytes = $utf8.GetBytes($text)
        $fs.Write($bytes, 0, $bytes.Length)
        $fs.Flush()
    }} finally {{
        $fs.Dispose()
    }}
}}

function Copy-BytesToExisting([string]$src, [string]$dst, [string]$label) {{
    if (-not [System.IO.File]::Exists($src)) {{
        throw "$label source missing: $src"
    }}
    $bytes = [System.IO.File]::ReadAllBytes($src)
    $fs = New-Object System.IO.FileStream($dst, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Write, [System.IO.FileShare]::Read)
    try {{
        $fs.SetLength(0)
        $fs.Write($bytes, 0, $bytes.Length)
        $fs.Flush()
    }} finally {{
        $fs.Dispose()
    }}
    Write-HelperLog ("copied {{0}} bytes {{1}} -> {{2}}" -f $bytes.Length, $src, $dst)
}}

function Invoke-HiddenWait([string]$file, [string[]]$argList, [int]$timeoutMs, [string]$label) {{
    $argString = [string]::Join(' ', $argList)
    Write-HelperLog ("starting {{0}}: {{1}} {{2}}" -f $label, $file, $argString)
    $started = [datetime]::UtcNow
    $p = Start-Process -FilePath $file -ArgumentList $argString -WorkingDirectory $cwd -WindowStyle Hidden -PassThru
    if ($null -eq $p) {{
        throw "$label Start-Process returned null"
    }}
    if (-not $p.WaitForExit($timeoutMs)) {{
        try {{ $p.Kill() }} catch {{ }}
        throw "$label timeout after ${{timeoutMs}}ms"
    }}
    $elapsedMs = ([datetime]::UtcNow - $started).TotalMilliseconds
    Write-HelperLog ("finished {{0}} exit={{1}} elapsed_ms={{2:N0}}" -f $label, $p.ExitCode, $elapsedMs)
    return $p.ExitCode
}}

try {{
    Write-Status 'RUNNING'
    Write-HelperLog 'elevated helper start'
    $env:SCRABBLE_ENGINE = 'rust'
    $env:PYTHONUNBUFFERED = '1'
    $env:_NT_SYMBOL_PATH = $pdbDir
    $env:_NT_SOURCE_PATH = $srcDir
    Write-HelperLog ('_NT_SYMBOL_PATH=' + $env:_NT_SYMBOL_PATH)
    Write-HelperLog ('_NT_SOURCE_PATH=' + $env:_NT_SOURCE_PATH)

    $runArgs = @(
        '/AcceptEULA',
        '/NoGui',
        ('/LogFile:"' + $runLogElevated + '"'),
        ('/DataFile:"' + $etl + '"'),
        ('/CpuSampleMSec:' + $cpuSampleMsec),
        ('/MaxCollectSec:' + $maxCollectSec),
        '/Merge:true',
        '/Zip:false',
        '/NoView',
        '/TrustPdbs',
        '/ShowUnknownAddresses',
        'run',
        ('"' + $python + '"'),
        ('"' + $scriptPath + '"'),
        '--mode',
        'workload',
        '--warmup-passes',
        $warmupPasses,
        '--recorded-passes',
        $recordedPasses,
        '--summary-path',
        ('"' + $sampledSummary + '"')
    )
    $t0 = [datetime]::UtcNow
    $runRc = Invoke-HiddenWait $perfview $runArgs $runTimeoutMs 'perfview-run'
    $runSec = ([datetime]::UtcNow - $t0).TotalSeconds
    if ([System.IO.File]::Exists($runLogElevated)) {{
        Copy-BytesToExisting $runLogElevated $runLogUser 'perfview-run-log'
    }} else {{
        Write-HelperLog 'perfview run log missing; not copied'
    }}
    if ($runRc -ne 0) {{
        throw "PerfView run exit $runRc"
    }}
    if ($runSec -gt $captureCapSlackSec) {{
        throw ("PerfView run wall {{0:N3}}s exceeded capture budget slack {{1}}s" -f $runSec, $captureCapSlackSec)
    }}
    if (-not [System.IO.File]::Exists($etl)) {{
        throw "ETL missing after run: $etl"
    }}
    $runLogText = ''
    if ([System.IO.File]::Exists($runLogElevated)) {{
        $runLogText = [System.IO.File]::ReadAllText($runLogElevated)
    }}
    if ($runLogText -notmatch $doneSuccessPattern) {{
        throw 'PerfView run log did not contain terminal [DONE <time> SUCCESS: ...] marker'
    }}

    $csvArgs = @(
        '/AcceptEULA',
        '/NoGui',
        ('/LogFile:"' + $csvLogElevated + '"'),
        '/TrustPdbs',
        '/ShowUnknownAddresses',
        'UserCommand',
        'SaveCPUStacksAsCsv',
        ('"' + $etl + '"'),
        'python',
        '1',
        'GreatestMSec'
    )
    $csvRc = Invoke-HiddenWait $perfview $csvArgs $csvTimeoutMs 'perfview-csv'
    if ([System.IO.File]::Exists($csvLogElevated)) {{
        Copy-BytesToExisting $csvLogElevated $csvLogUser 'perfview-csv-log'
    }} else {{
        Write-HelperLog 'perfview csv log missing; not copied'
    }}
    $csvLogText = ''
    if ([System.IO.File]::Exists($csvLogElevated)) {{
        $csvLogText = [System.IO.File]::ReadAllText($csvLogElevated)
    }}
    $csvLogSuccess = $csvLogText -match $doneSuccessPattern
    $intermediateExists = [System.IO.File]::Exists($intermediateCsv)
    $intermediateBytes = 0
    if ($intermediateExists) {{
        $intermediateBytes = (Get-Item $intermediateCsv).Length
    }}
    $intermediateOk = $intermediateExists -and ($intermediateBytes -gt 0)
    if ($csvRc -ne 0) {{
        if ($csvLogSuccess -and $intermediateOk) {{
            Write-HelperLog ("SaveCPUStacksAsCsv exit $csvRc accepted: terminal SUCCESS marker and nonempty intermediate CSV ($intermediateBytes bytes); copied log preserved")
        }} else {{
            throw ("PerfView SaveCPUStacksAsCsv exit $csvRc without terminal SUCCESS log and nonempty CSV (log_success=$csvLogSuccess intermediate_ok=$intermediateOk bytes=$intermediateBytes); copied log preserved")
        }}
    }}
    if (-not $intermediateExists) {{
        throw "SaveCPUStacksAsCsv did not produce $intermediateCsv"
    }}
    if ($intermediateBytes -le 0) {{
        throw "SaveCPUStacksAsCsv produced empty $intermediateCsv"
    }}
    Copy-BytesToExisting $intermediateCsv $finalCsv 'cpu-stacks-csv'
    $metricsJson = '{{"status":"ok","perfview_run_s":' + $runSec.ToString([cultureinfo]::InvariantCulture) + '}}'
    Write-ExistingText $metricsPath $metricsJson
    Write-HelperLog 'elevated helper SUCCESS'
    Write-Status 'SUCCESS'
    exit 0
}} catch {{
    $err = $_.Exception.Message
    try {{ Write-HelperLog ("FAIL " + $err) }} catch {{ }}
    try {{ Write-Status ("FAIL " + $err) }} catch {{ }}
    exit 1
}}
"""
    path.write_text(script.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def _wait_elevated_helper(
    helper: Path,
    status_path: Path,
    timeout_s: int,
    launch_log: Path,
    inspect_paths: list[Path],
) -> None:
    inner_args = "-NoProfile -ExecutionPolicy Bypass -File {0}".format(
        _win_argv_quote(str(helper))
    )
    command = (
        "$p = Start-Process -FilePath powershell.exe -ArgumentList {args} "
        "-Verb RunAs -WindowStyle Hidden -Wait -PassThru; "
        "if ($null -eq $p) {{ Write-Output 'ERR Start-Process returned null'; exit 1 }}; "
        "exit $p.ExitCode"
    ).format(args=_ps_single_quote(inner_args))
    argv = [
        "powershell.exe",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        command,
    ]
    try:
        completed = subprocess.run(
            argv,
            cwd=str(MITSAKE),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        detail = _diagnostic_tail(inspect_paths)
        raise RuntimeError(
            "elevated helper wait timed out after "
            f"{timeout_s}s (UAC prompt or PerfView hang?). diagnostics:\n{detail}"
        ) from exc
    launch_log.write_text(
        "argv="
        + json.dumps(argv)
        + "\nreturncode="
        + str(completed.returncode)
        + "\n--- stdout ---\n"
        + (completed.stdout or "")
        + "\n--- stderr ---\n"
        + (completed.stderr or "")
        + "\n",
        encoding="utf-8",
    )
    try:
        status = status_path.read_text(encoding="utf-8", errors="replace").strip()
    except PermissionError as exc:
        raise RuntimeError(
            f"elevated status file unreadable: {status_path}"
        ) from exc
    if status != "SUCCESS":
        detail = _diagnostic_tail(inspect_paths)
        raise RuntimeError(
            "elevated helper did not report SUCCESS "
            f"(status={status!r} rc={completed.returncode}). diagnostics:\n{detail}"
        )
    if completed.returncode != 0:
        detail = _diagnostic_tail(inspect_paths)
        raise RuntimeError(
            "elevated helper SUCCESS status with nonzero rc="
            f"{completed.returncode}. diagnostics:\n{detail}"
        )


def _orchestrate(args: argparse.Namespace) -> int:
    if args.cpu_sample_msec <= 0 or args.cpu_sample_msec > 1.0:
        raise ValueError("cpu-sample-msec must be in (0, 1]")
    perfview = Path(args.perfview)
    if not perfview.is_file():
        raise RuntimeError(f"PerfView executable missing: {perfview}")
    if not VENV_PYTHON.is_file():
        raise RuntimeError(f"mitsake venv python missing: {VENV_PYTHON}")
    if not RELEASE_PDB.is_file():
        raise RuntimeError(f"release PDB missing: {RELEASE_PDB}")

    workdir = Path(tempfile.mkdtemp(prefix="m951_perfview_etw_"))
    print(f"TEMP_DIR={workdir}", flush=True)
    unsampled_summary = workdir / "unsampled_summary.json"
    sampled_summary = workdir / "sampled_summary.json"
    etl = workdir / "m951_movegen.etl"
    run_log = workdir / "perfview_run.log"
    csv_log = workdir / "perfview_csv.log"
    run_log_elevated = workdir / "perfview_run.elevated.log"
    csv_log_elevated = workdir / "perfview_csv.elevated.log"
    child_unsampled_log = workdir / "unsampled_subprocess.log"
    launch_log = workdir / "elevated_launch.log"
    helper_log = workdir / "elevated_helper.log"
    status_path = workdir / "elevated_status.txt"
    helper_ps1 = workdir / "elevated_capture.ps1"
    metrics_path = workdir / "elevated_metrics.json"
    intermediate_csv = _csv_path_for_etl(etl)
    final_csv = workdir / "m951_movegen.cpu_stacks.csv"
    report_path = workdir / "feasibility_report.json"
    print(f"ETL={etl}", flush=True)
    print(f"REPORT={report_path}", flush=True)

    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["PYTHONUNBUFFERED"] = "1"
    env["_NT_SYMBOL_PATH"] = str(RELEASE_PDB.parent)
    env["_NT_SOURCE_PATH"] = str(NATIVE_SRC)

    script = str(Path(__file__).resolve())
    python = str(VENV_PYTHON)
    child = [
        python,
        script,
        "--mode",
        "workload",
        "--warmup-passes",
        str(args.warmup_passes),
        "--recorded-passes",
        str(args.recorded_passes),
    ]

    t_unsampled = time.perf_counter()
    _run_checked(
        child + ["--summary-path", str(unsampled_summary)],
        cwd=MITSAKE,
        env=env,
        timeout_s=WORKLOAD_TIMEOUT_SEC,
        log_path=child_unsampled_log,
    )
    unsampled_wall_s = time.perf_counter() - t_unsampled
    unsampled = _load_summary(unsampled_summary)

    _precreate_file(sampled_summary, "{}\n")
    _precreate_file(final_csv, "")
    _precreate_file(run_log, "")
    _precreate_file(csv_log, "")
    _precreate_file(helper_log, "")
    _precreate_file(status_path, "PENDING\n")
    _precreate_file(launch_log, "")
    _precreate_file(metrics_path, "{}\n")

    quoted = {
        "status": _ps_single_quote(str(status_path)),
        "helper_log": _ps_single_quote(str(helper_log)),
        "run_log": _ps_single_quote(str(run_log)),
        "csv_log": _ps_single_quote(str(csv_log)),
        "run_log_elevated": _ps_single_quote(str(run_log_elevated)),
        "csv_log_elevated": _ps_single_quote(str(csv_log_elevated)),
        "perfview": _ps_single_quote(str(perfview)),
        "python": _ps_single_quote(python),
        "script": _ps_single_quote(script),
        "cwd": _ps_single_quote(str(MITSAKE)),
        "etl": _ps_single_quote(str(etl)),
        "sampled_summary": _ps_single_quote(str(sampled_summary)),
        "metrics": _ps_single_quote(str(metrics_path)),
        "intermediate_csv": _ps_single_quote(str(intermediate_csv)),
        "final_csv": _ps_single_quote(str(final_csv)),
        "pdb_dir": _ps_single_quote(str(RELEASE_PDB.parent)),
        "src_dir": _ps_single_quote(str(NATIVE_SRC)),
        "cpu_sample_msec": _ps_single_quote(str(args.cpu_sample_msec)),
        "max_collect_sec": _ps_single_quote(str(CAPTURE_CAP_SEC)),
        "run_timeout_ms": str(PERFVIEW_RUN_TIMEOUT_SEC * 1000),
        "csv_timeout_ms": str(CSV_TIMEOUT_SEC * 1000),
        "capture_cap_slack_sec": str(CAPTURE_CAP_SEC + 30),
        "warmup_passes": _ps_single_quote(str(args.warmup_passes)),
        "recorded_passes": _ps_single_quote(str(args.recorded_passes)),
        "done_success_pattern": _ps_single_quote(PERFVIEW_DONE_SUCCESS_PATTERN),
    }
    _write_elevated_helper(helper_ps1, quoted=quoted)

    inspect_paths = [
        status_path,
        helper_log,
        launch_log,
        run_log,
        csv_log,
        sampled_summary,
        metrics_path,
    ]
    t_sampled = time.perf_counter()
    _wait_elevated_helper(
        helper_ps1,
        status_path,
        ELEVATED_PARENT_TIMEOUT_SEC,
        launch_log,
        inspect_paths,
    )
    elevated_wall_s = time.perf_counter() - t_sampled
    try:
        metrics_raw = metrics_path.read_text(encoding="utf-8")
        metrics = json.loads(metrics_raw)
        sampled_wall_s = float(metrics["perfview_run_s"])
    except (PermissionError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            f"elevated metrics missing or invalid after SUCCESS status: {metrics_path}"
        ) from exc
    if sampled_wall_s > CAPTURE_CAP_SEC + 30:
        raise RuntimeError(
            f"PerfView run wall {sampled_wall_s:.3f}s exceeded capture budget "
            f"{CAPTURE_CAP_SEC}s plus merge slack"
        )
    sampled = _load_summary(sampled_summary)
    parity = _compare_parity(unsampled, sampled)
    if not parity["parity_ok"]:
        raise RuntimeError(f"sampled/unsampled action-count parity failed: {parity}")

    try:
        final_stat = final_csv.stat()
    except PermissionError as exc:
        raise RuntimeError(
            f"final CSV unreadable after in-place copy: {final_csv}"
        ) from exc
    if final_stat.st_size <= 0:
        raise RuntimeError(f"final CSV empty after in-place copy: {final_csv}")
    print(f"CSV={final_csv}", flush=True)

    analysis = _analyze_csv(final_csv)
    unsampled_loop = float(unsampled["recorded_loop_s"])
    sampled_loop = float(sampled["recorded_loop_s"])
    overhead = None if unsampled_loop <= 0 else sampled_loop / unsampled_loop
    wall_overhead = None if unsampled_wall_s <= 0 else sampled_wall_s / unsampled_wall_s

    report = {
        "status": "ok",
        "diagnostic_rng_seed": DIAGNOSTIC_SEED,
        "temp_dir": str(workdir),
        "etl": str(etl),
        "csv": str(final_csv),
        "intermediate_csv": str(intermediate_csv),
        "pdb": str(RELEASE_PDB),
        "pdb_bytes": RELEASE_PDB.stat().st_size,
        "perfview": str(perfview),
        "cpu_sample_msec": args.cpu_sample_msec,
        "position_count": POSITION_COUNT,
        "warmup_passes": args.warmup_passes,
        "recorded_passes": args.recorded_passes,
        "unsampled_recorded_loop_s": unsampled_loop,
        "sampled_recorded_loop_s": sampled_loop,
        "sampling_overhead_ratio_recorded_loop": overhead,
        "unsampled_process_wall_s": unsampled_wall_s,
        "sampled_perfview_run_wall_s": sampled_wall_s,
        "sampled_elevated_helper_wall_s": elevated_wall_s,
        "sampling_overhead_ratio_process_wall": wall_overhead,
        "parity": {
            "shape_parity": parity["shape_parity"],
            "action_count_sequence_parity": parity["action_count_sequence_parity"],
            "action_count_sum_unsampled": parity["action_count_sum_unsampled"],
            "action_count_sum_sampled": parity["action_count_sum_sampled"],
            "parity_ok": parity["parity_ok"],
        },
        "resolution": analysis,
        "feasibility_native_file_line": analysis["feasibility_file_line"],
        "fail_closed_note": (
            "feasibility_native_file_line is true only when CSV frame names "
            "contain both movegen.rs and a line number. PDB/module/Rust-symbol "
            "hits alone do not count as source-line resolution."
        ),
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=True), flush=True)
    if not analysis["feasibility_file_line"]:
        return 2
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.mode == "workload":
            if not args.summary_path:
                raise ValueError("--summary-path is required for --mode workload")
            os.environ["SCRABBLE_ENGINE"] = "rust"
            _run_workload(
                Path(args.summary_path),
                args.warmup_passes,
                args.recorded_passes,
            )
            return 0
        return _orchestrate(args)
    except Exception as exc:
        print(f"FAIL|{type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
