"""Parent-enforced, one-shot M690 Tier 2 resource/reference preflight."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
INPUT = EXP / "M-690_pilot_positions.json"
FREEZE = EXP / "M-690_implementation_freeze.json"
OUT = EXP / "M-690_runtime_preflight.json"
ROOT_CAP_SECONDS = 30.0
TOTAL_CAP_SECONDS = 20 * 60.0
from scripts.m690_collect_positions import _root_hash


def _verify_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in freeze["source_sha256"].items():
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(f"frozen M690 input is missing: {path}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"M690 source freeze mismatch: {relative}")
    native = Path(freeze["native_extension"]["path"])
    if not native.is_file() or hashlib.sha256(native.read_bytes()).hexdigest() != \
            freeze["native_extension"]["sha256"]:
        raise RuntimeError("M690 loaded native extension differs from implementation freeze")
    return freeze


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M690 preflight: {OUT}")
    _verify_freeze()
    source = json.loads(INPUT.read_text(encoding="utf-8"))
    if source.get("split") != "pilot" or not source.get("complete"):
        raise RuntimeError("M690 pilot public-position cohort is incomplete or mislabeled")
    source_payload = dict(source)
    recorded_collection_hash = source_payload.pop("collection_sha256", None)
    actual_collection_hash = hashlib.sha256(
        json.dumps(source_payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if recorded_collection_hash != actual_collection_hash:
        raise RuntimeError("M690 pilot collection hash mismatch")
    rows = source.get("rows", [])
    if len(rows) != 12 or source.get("phase_counts") != {
            "opening": 4, "midgame": 4, "low_bag": 4}:
        raise RuntimeError("M690 pilot must contain exactly four roots per phase")
    if any(_root_hash(row) != row.get("root_sha256") for row in rows):
        raise RuntimeError("M690 pilot root hash mismatch")

    started = time.monotonic()
    results = []
    failure = None
    with tempfile.TemporaryDirectory(prefix="m690_public_root_") as temp_name:
        temp_dir = Path(temp_name)
        for index, row in enumerate(rows):
            if time.monotonic() - started >= TOTAL_CAP_SECONDS:
                failure = "20-minute parent cap reached"
                break
            input_path = temp_dir / f"root_{index:02d}.json"
            input_path.write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
            command = [sys.executable, str(ENGINE / "scripts/m690_position_worker.py"),
                       str(input_path)]
            worker_started = time.monotonic()
            remaining = TOTAL_CAP_SECONDS - (worker_started - started)
            try:
                completed = subprocess.run(
                    command, cwd=ENGINE, capture_output=True, text=True,
                    timeout=min(ROOT_CAP_SECONDS, remaining),
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except subprocess.TimeoutExpired:
                elapsed = (time.monotonic() - worker_started) * 1000.0
                results.append({
                    "root_sha256": row["root_sha256"], "phase": row["phase"],
                    "status": "TIMEOUT", "parent_elapsed_ms": elapsed,
                })
                failure = ("20-minute total cap reached"
                           if remaining < ROOT_CAP_SECONDS
                           else f"30-second root cap hit at pilot index {index}")
                break
            elapsed = (time.monotonic() - worker_started) * 1000.0
            if completed.returncode != 0:
                results.append({
                    "root_sha256": row["root_sha256"], "phase": row["phase"],
                    "status": "WORKER_FAIL", "parent_elapsed_ms": elapsed,
                    "return_code": completed.returncode,
                    "stderr_sha256": hashlib.sha256(completed.stderr.encode()).hexdigest(),
                })
                failure = f"worker failed at pilot index {index}"
                break
            try:
                worker = json.loads(completed.stdout.strip().splitlines()[-1])
            except (IndexError, json.JSONDecodeError) as exc:
                raise RuntimeError("M690 worker did not emit valid telemetry JSON") from exc
            if worker.get("root_sha256") != row["root_sha256"]:
                raise RuntimeError("M690 worker root identity mismatch")
            if (worker.get("status") != "PASS"
                    or worker.get("pssh_logical_calls") != 24
                    or worker.get("ucb1_logical_calls") != 24
                    or worker.get("reference_rollouts") != 1024
                    or worker.get("selected_actions_or_rewards_persisted") is not False):
                raise RuntimeError("M690 worker violated frozen sample or output contract")
            results.append({
                "root_sha256": worker["root_sha256"], "phase": worker["phase"],
                "status": worker["status"], "parent_elapsed_ms": elapsed,
                "worker_elapsed_ms": worker["elapsed_ms"],
                "pssh_logical_calls": worker["pssh_logical_calls"],
                "ucb1_logical_calls": worker["ucb1_logical_calls"],
                "unique_exploration_rollouts": worker["unique_exploration_rollouts"],
                "reference_rollouts": worker["reference_rollouts"],
                "reference_stable": worker["reference_stable"],
            })

    total_seconds = time.monotonic() - started
    passed_roots = [row for row in results if row["status"] == "PASS"]
    stable_count = sum(bool(row.get("reference_stable")) for row in passed_roots)
    parent_times = [float(row["parent_elapsed_ms"]) for row in results]
    p95 = sorted(parent_times)[math.ceil(0.95 * len(parent_times)) - 1] if parent_times else None
    passed = (
        failure is None and len(passed_roots) == 12 and stable_count >= 10
        and max(parent_times, default=float("inf")) <= ROOT_CAP_SECONDS * 1000
        and total_seconds <= TOTAL_CAP_SECONDS
    )
    payload = {
        "experiment": "M690", "kind": "Tier 2 resource/reference-stability feasibility only",
        "status": "PASS" if passed else "FAIL",
        "failure": failure, "source_collection_sha256": source["collection_sha256"],
        "implementation_freeze_sha256": _verify_freeze()["freeze_sha256"],
        "phase_counts": {phase: sum(row["phase"] == phase for row in passed_roots)
                         for phase in ("opening", "midgame", "low_bag")},
        "completed_roots": len(passed_roots), "stable_reference_roots": stable_count,
        "per_root_cap_ms": ROOT_CAP_SECONDS * 1000,
        "parent_total_cap_seconds": TOTAL_CAP_SECONDS,
        "parent_total_seconds": round(total_seconds, 6),
        "parent_latency_p95_ms": p95,
        "rows": results,
        "selected_actions_rewards_reference_means_persisted": False,
        "source_game_outcomes_persisted": False,
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))
    if not passed:
        raise SystemExit("M690 Tier 2 failed; do not reserve development/held-out frames")


if __name__ == "__main__":
    main()
