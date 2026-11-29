"""One-shot M771 comparison of 10 ms psutil sampling with direct process handles."""

from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes
import hashlib
import json
import os
import random
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = VAULT / "M-771_source_freeze.json"
PREREG = VAULT / "M-771_process_census_preregistration.md"
CHILD = VAULT / "M-771_process_probe_child.exe"
TARGET_NAME = CHILD.name.lower()
STRATA_MS = (1, 5, 10, 25, 100)
REPETITIONS = 3
CHILDREN_PER_STRATUM = 30
RANDOM_SEED = 7712026
POLL_SECONDS = 0.010


class FILETIME(ctypes.Structure):
    _fields_ = [("low", ctypes.wintypes.DWORD), ("high", ctypes.wintypes.DWORD)]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_freeze() -> dict[str, Any]:
    if not FREEZE.is_file():
        raise RuntimeError(f"missing source freeze: {FREEZE}")
    manifest = json.loads(FREEZE.read_text(encoding="utf-8"))
    mismatches = []
    for rel, expected in manifest["source_hashes"].items():
        path = REPO / rel
        if not path.is_file() or sha256(path) != expected:
            mismatches.append(rel)
    if mismatches:
        raise RuntimeError("source freeze mismatch: " + ", ".join(mismatches))
    return manifest


def process_times(handle: int) -> dict[str, float]:
    kernel = FILETIME()
    user = FILETIME()
    creation = FILETIME()
    exit_time = FILETIME()
    fn = ctypes.WinDLL("kernel32", use_last_error=True).GetProcessTimes
    fn.argtypes = [
        ctypes.wintypes.HANDLE,
        ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME),
        ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME),
    ]
    fn.restype = ctypes.wintypes.BOOL
    if not fn(
        ctypes.wintypes.HANDLE(handle),
        ctypes.byref(creation), ctypes.byref(exit_time),
        ctypes.byref(kernel), ctypes.byref(user),
    ):
        raise ctypes.WinError(ctypes.get_last_error())

    def ticks(value: FILETIME) -> int:
        return (value.high << 32) | value.low

    created_ticks = ticks(creation)
    exited_ticks = ticks(exit_time)
    if created_ticks <= 0 or exited_ticks <= created_ticks:
        raise RuntimeError("GetProcessTimes did not return a completed process lifetime")
    created = created_ticks / 10_000_000.0 - 11_644_473_600.0
    exited = exited_ticks / 10_000_000.0 - 11_644_473_600.0
    return {
        "create_time_unix": created,
        "exit_time_unix": exited,
        "lifetime_ms": (exited - created) * 1000.0,
        "cpu_seconds": (ticks(kernel) + ticks(user)) / 10_000_000.0,
    }


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line.lstrip("\ufeff")) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def wilson_interval(successes: int, total: int, z: float = 1.959963984540054) -> list[float] | None:
    if total <= 0:
        return None
    p = successes / total
    denom = 1.0 + z * z / total
    center = (p + z * z / (2.0 * total)) / denom
    radius = z * ((p * (1.0 - p) / total + z * z / (4.0 * total * total)) ** 0.5) / denom
    return [max(0.0, center - radius), min(1.0, center + radius)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="run the preregistered one-shot process census")
    parser.add_argument("--out", type=Path, default=VAULT / "M-771_measurements.json")
    args = parser.parse_args()
    if not args.execute:
        parser.error("collection requires explicit --execute")
    if os.name != "nt":
        parser.error("M771 requires Windows process handles and GetProcessTimes")
    out = args.out.resolve()
    raw_dir = VAULT / "M-771_data"
    if out.exists() or raw_dir.exists():
        parser.error("refusing to overwrite existing M771 artifacts")
    if not CHILD.is_file():
        parser.error(f"missing frozen fixture executable: {CHILD}")

    started_wall = time.perf_counter()
    source_freeze = verify_freeze()
    raw_dir.mkdir(parents=True, exist_ok=False)
    manifest_path = raw_dir / "spawn_manifest.jsonl"
    samples_path = raw_dir / "poll_samples.jsonl"
    coordinator_pid = os.getpid()
    children: list[dict[str, Any]] = []
    samples: list[dict[str, Any]] = []
    observer_errors: list[str] = []
    observer_stop = threading.Event()
    observer_started = threading.Event()
    root = psutil.Process(coordinator_pid)
    cpu_by_pid: dict[int, float] = {}
    cpu_by_identity: dict[tuple[int, int], float] = {}
    observed_pids: set[int] = set()
    observed_identities: set[tuple[int, int]] = set()

    def observe() -> None:
        observer_started.set()
        while not observer_stop.is_set():
            tick_start = time.perf_counter()
            try:
                descendants = root.children(recursive=True)
                for proc in descendants:
                    try:
                        if proc.name().lower() != TARGET_NAME:
                            continue
                        created = proc.create_time()
                        times = proc.cpu_times()
                        cpu = times.user + times.system
                        identity = (proc.pid, round(created * 1_000_000))
                        observed_pids.add(proc.pid)
                        observed_identities.add(identity)
                        cpu_by_pid[proc.pid] = max(cpu_by_pid.get(proc.pid, 0.0), cpu)
                        cpu_by_identity[identity] = max(cpu_by_identity.get(identity, 0.0), cpu)
                        samples.append({
                            "pid": proc.pid,
                            "create_time_unix": created,
                            "cpu_seconds": cpu,
                            "sample_elapsed_seconds": time.perf_counter() - started_wall,
                        })
                    except psutil.Error as exc:
                        observer_errors.append(f"{type(exc).__name__}:{exc}")
            except psutil.Error as exc:
                observer_errors.append(f"{type(exc).__name__}:{exc}")
            remaining = POLL_SECONDS - (time.perf_counter() - tick_start)
            if remaining > 0:
                observer_stop.wait(remaining)

    observer = None
    child_errors: list[str] = []
    observer = threading.Thread(target=observe, name="m771-10ms-process-observer", daemon=True)
    observer.start()
    observer_ready = observer_started.wait(timeout=2.0)
    rng = random.Random(RANDOM_SEED)
    cases = [
        (rep, duration_ms, ordinal)
        for rep in range(REPETITIONS)
        for duration_ms in STRATA_MS
        for ordinal in range(CHILDREN_PER_STRATUM)
    ]
    rng.shuffle(cases)
    resource_timeout = False
    with manifest_path.open("w", encoding="utf-8", newline="\n") as manifest_stream:
        for case_index, (rep, duration_ms, ordinal) in enumerate(cases):
            if time.perf_counter() - started_wall >= 180.0:
                resource_timeout = True
                break
            proc = subprocess.Popen(
                [str(CHILD), str(duration_ms)],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            launch_return = time.perf_counter()
            row = {
                "case_index": case_index,
                "repetition": rep,
                "target_runtime_ms": duration_ms,
                "ordinal": ordinal,
                "pid": proc.pid,
                "parent_pid": coordinator_pid,
                "launch_return_elapsed_seconds": launch_return - started_wall,
            }
            manifest_stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            manifest_stream.flush()
            children.append({**row, "process": proc})
            time.sleep(rng.uniform(0.0, 0.012))
    for item in children:
        proc = item["process"]
        try:
            item["exit_code"] = proc.wait(timeout=5.0)
            item.update({f"direct_{key}": value for key, value in process_times(proc._handle).items()})
        except Exception as exc:  # preserve the one-shot failure as an artifact
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            item["exit_code"] = None
            child_errors.append(f"pid={proc.pid}:{type(exc).__name__}:{exc}")
    observer_stop.set()
    observer.join(timeout=2.0)

    if observer is not None and observer.is_alive():
        observer_stop.set()
        observer.join(timeout=2.0)

    manifest_rows = read_jsonl(manifest_path)
    poll_ids = {row["pid"] for row in manifest_rows}
    poller_missed = sorted(poll_ids - observed_pids)
    expected_pid_set = set(poll_ids)
    pid_collision_rows = len(manifest_rows) - len(expected_pid_set)
    child_by_case = {item["case_index"]: item for item in children}
    direct_cpu_by_case = {
        index: item["direct_cpu_seconds"]
        for index, item in child_by_case.items()
        if "direct_cpu_seconds" in item
    }
    direct_created_by_case = {
        index: item["direct_create_time_unix"]
        for index, item in child_by_case.items()
        if "direct_create_time_unix" in item
    }
    fixture_integrity = (
        observer_ready
        and not resource_timeout
        and len(manifest_rows) == REPETITIONS * len(STRATA_MS) * CHILDREN_PER_STRATUM
        and len({row["case_index"] for row in manifest_rows}) == len(manifest_rows)
        and len(children) == len(manifest_rows)
        and all(item.get("exit_code") == 0 for item in children)
        and len(direct_cpu_by_case) == len(manifest_rows)
        and len(direct_created_by_case) == len(manifest_rows)
        and not child_errors
    )

    actual_ms_by_case: dict[int, float] = {}
    pooled_strata = []
    identity_observed_cases: set[int] = set()
    ambiguous_identity_cases: set[int] = set()
    samples_by_pid: dict[int, list[dict[str, Any]]] = {}
    for sample in samples:
        samples_by_pid.setdefault(sample["pid"], []).append(sample)
    for row in manifest_rows:
        case_index = row["case_index"]
        pid = row["pid"]
        created = direct_created_by_case.get(case_index)
        if created is None:
            ambiguous_identity_cases.add(case_index)
            continue
        actual_ms_by_case[case_index] = child_by_case[case_index].get("direct_lifetime_ms", -1.0)
        matching = [
            sample for sample in samples_by_pid.get(pid, [])
            if abs(sample["create_time_unix"] - created) <= 0.100
        ]
        if matching:
            identity_observed_cases.add(case_index)
    for pid in expected_pid_set:
        cases_for_pid = [row for row in manifest_rows if row["pid"] == pid]
        if len(cases_for_pid) > 1:
            times = sorted(direct_created_by_case.get(row["case_index"], -1.0) for row in cases_for_pid)
            for first, second in zip(times, times[1:]):
                if second - first <= 0.100:
                    ambiguous_identity_cases.update(row["case_index"] for row in cases_for_pid)

    fixture_integrity = (
        fixture_integrity
        and len(actual_ms_by_case) == len(manifest_rows)
        and all(duration >= 0.0 for duration in actual_ms_by_case.values())
    )

    strata = []
    for duration_ms in STRATA_MS:
        for rep in range(REPETITIONS):
            group = [row for row in manifest_rows if row["target_runtime_ms"] == duration_ms and row["repetition"] == rep]
            pids = {row["pid"] for row in group}
            case_indexes = {row["case_index"] for row in group}
            observed_cases = case_indexes & identity_observed_cases
            strata.append({
                "target_runtime_ms": duration_ms,
                "repetition": rep,
                "spawned": len(group),
                "observed_process_identity": len(observed_cases),
                "legacy_pid_observed_spawn_rows": sum(row["pid"] in observed_pids for row in group),
                "missed_case_indices": sorted(case_indexes - observed_cases),
                "ground_truth_cpu_seconds": sum(direct_cpu_by_case.get(i, 0.0) for i in case_indexes),
                "sampled_cpu_seconds_pid_max": sum(cpu_by_pid.get(pid, 0.0) for pid in pids),
                "sampled_cpu_seconds_identity_max": sum(
                    cpu for identity, cpu in cpu_by_identity.items() if identity[0] in pids
                ),
            })

    for duration_ms in STRATA_MS:
        group = [row for row in manifest_rows if row["target_runtime_ms"] == duration_ms]
        pids = {row["pid"] for row in group}
        observed = sum(row["case_index"] in identity_observed_cases for row in group)
        pooled_strata.append({
            "target_runtime_ms": duration_ms,
            "spawned": len(group),
            "observed_process_identity": observed,
            "legacy_pid_observed_spawn_rows": sum(row["pid"] in observed_pids for row in group),
            "missed_case_indices": sorted(row["case_index"] for row in group if row["case_index"] not in identity_observed_cases),
            "coverage": observed / len(group) if group else None,
            "coverage_wilson_95": wilson_interval(observed, len(group)),
            "actual_lifetime_ms": [
                actual_ms_by_case[row["case_index"]]
                for row in group if row["case_index"] in actual_ms_by_case
            ],
            "ground_truth_cpu_seconds": sum(
                direct_cpu_by_case.get(row["case_index"], 0.0) for row in group
            ),
            "sampled_cpu_seconds_pid_max": sum(cpu_by_pid.get(pid, 0.0) for pid in pids),
        })

    child_cpu_total = sum(direct_cpu_by_case.values())
    elapsed_total = time.perf_counter() - started_wall
    resource_budget_pass = not resource_timeout and elapsed_total <= 180.0 and child_cpu_total <= 120.0
    fixture_integrity = fixture_integrity and resource_budget_pass
    h1_support = (
        fixture_integrity
        and not ambiguous_identity_cases
        and any(next(row for row in pooled_strata if row["target_runtime_ms"] == d)["coverage"] < 0.99 for d in (1, 5, 10))
        and next(row for row in pooled_strata if row["target_runtime_ms"] == 100)["coverage"] >= 0.99
    )
    h1_falsified_for_fixture = (
        fixture_integrity
        and all(row["coverage"] == 1.0 for row in pooled_strata)
        and len(expected_pid_set) == len(manifest_rows)
        and not ambiguous_identity_cases
    )

    with samples_path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in samples:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    child_results_path = raw_dir / "child_results.jsonl"
    with child_results_path.open("w", encoding="utf-8", newline="\n") as stream:
        for item in children:
            row = {key: value for key, value in item.items() if key != "process"}
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    metrics = {
        "experiment_id": "M-771",
        "status": "INTEGRITY_PASS" if fixture_integrity else "INFEASIBLE_PROCESS_OR_FIXTURE_INTEGRITY",
        "preregistration": PREREG.name,
        "source_freeze": FREEZE.name,
        "source_freeze_id": source_freeze.get("freeze_id"),
        "collector_python": sys.version,
        "coordinator_pid": coordinator_pid,
        "observer_ready": observer_ready,
        "fixture_integrity_pass": fixture_integrity,
        "census_oracle": "CreateProcess-returned PIDs and retained process handles; GetProcessTimes",
        "hypothesis_disposition": (
            "SUPPORTS_SHORT_LIFETIME_MISS" if h1_support
            else "FALSIFIES_SHORT_LIFETIME_MISS_FOR_FIXTURE" if h1_falsified_for_fixture
            else "INCONCLUSIVE" if fixture_integrity
            else "INFEASIBLE"
        ),
        "expected_child_count": REPETITIONS * len(STRATA_MS) * CHILDREN_PER_STRATUM,
        "spawn_manifest_rows": len(manifest_rows),
        "direct_handle_cpu_records": len(direct_cpu_by_case),
        "legacy_poll_unique_pid_count": len(expected_pid_set & observed_pids),
        "legacy_poll_missed_count": len(poller_missed),
        "legacy_poll_missed_pids": poller_missed,
        "pid_collision_rows": pid_collision_rows,
        "observed_process_identity_count": len(identity_observed_cases),
        "ambiguous_process_identity_cases": sorted(ambiguous_identity_cases),
        "observer_errors": observer_errors,
        "child_errors": child_errors,
        "strata": strata,
        "pooled_strata": pooled_strata,
        "total_wall_seconds": elapsed_total,
        "total_ground_truth_child_cpu_seconds": child_cpu_total,
        "resource_budget_pass": resource_budget_pass,
        "resource_timeout": resource_timeout,
        "raw_files": {
            "spawn_manifest": str(manifest_path),
            "child_results": str(child_results_path),
            "poll_samples": str(samples_path),
        },
        "source_hashes": source_freeze["source_hashes"],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment_id": metrics["experiment_id"],
        "status": metrics["status"],
        "spawned": len(manifest_rows),
        "legacy_poll_missed": len(poller_missed),
        "ground_truth_processes": len(direct_created_by_case),
        "result": str(out),
    }, indent=2))
    return 0 if fixture_integrity else 2


if __name__ == "__main__":
    raise SystemExit(main())
