"""Run sealed M674 development/heldout stages under one three-hour cap."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
CAP_SECONDS = 10_800.0

from m674_freeze import (
    freeze_development,
    verify_cohort,
    verify_development,
    verify_source,
)


def _save(path: Path, value: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _kill_tree(process: subprocess.Popen) -> None:
    subprocess.run(
        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    process.wait()


def _run_step(
    stage: str,
    name: str,
    command: list[str],
    manifest: dict,
    stage_started: float,
    stage_base_seconds: float,
) -> None:
    remaining = CAP_SECONDS - stage_base_seconds - (time.monotonic() - stage_started)
    if remaining <= 0:
        raise TimeoutError("M674 combined three-hour evaluation cap reached")
    log_path = EXP / f"M-674_{stage}_{name}_console.log"
    if log_path.exists():
        raise RuntimeError(f"M674 {stage}/{name} console already exists; one attempt only")
    step_started = time.monotonic()
    with log_path.open("xb") as log:
        process = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        try:
            return_code = process.wait(timeout=remaining)
            timed_out = False
        except subprocess.TimeoutExpired:
            _kill_tree(process)
            return_code = process.returncode
            timed_out = True
    elapsed = time.monotonic() - step_started
    manifest["steps"].append({
        "stage": stage,
        "name": name,
        "return_code": return_code,
        "timed_out": timed_out,
        "wall_seconds": elapsed,
        "console": log_path.name,
    })
    manifest["completed_wall_seconds"] = stage_base_seconds + (time.monotonic() - stage_started)
    _save(EXP / "M-674_evaluation_manifest.json", manifest)
    if timed_out or return_code != 0:
        raise RuntimeError(f"M674 {stage}/{name} failed; reserved evaluation cohort is retired")


def run(stage: str) -> dict:
    source = verify_source()
    cohort = verify_cohort()
    if stage == "heldout":
        verify_development()
    manifest_path = EXP / "M-674_evaluation_manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("cohort_freeze_sha256") != cohort["freeze_sha256"]:
            raise RuntimeError("M674 evaluation manifest references another cohort")
        if stage == "development" or manifest.get("status") != "DEVELOPMENT_FROZEN_HELDOUT_READY":
            raise RuntimeError(f"M674 cannot start {stage} from status {manifest.get('status')}")
    else:
        if stage != "development":
            raise RuntimeError("M674 heldout cannot start before development freeze")
        manifest = {
            "experiment": "M674",
            "status": "DEVELOPMENT_RUNNING",
            "cap_seconds": CAP_SECONDS,
            "completed_wall_seconds": 0.0,
            "source_freeze_sha256": source["freeze_sha256"],
            "cohort_freeze_sha256": cohort["freeze_sha256"],
            "steps": [],
        }
        _save(manifest_path, manifest)
    started = time.monotonic()
    stage_base_seconds = float(manifest.get("completed_wall_seconds", 0.0))
    try:
        _run_step(
            stage,
            "evaluation",
            [sys.executable, str(ROOT / "scripts" / "m674_evaluate_cohort.py"), stage],
            manifest,
            started,
            stage_base_seconds,
        )
        _run_step(
            stage,
            "analysis",
            [sys.executable, str(ROOT / "scripts" / "m674_analyze.py"), stage],
            manifest,
            started,
            stage_base_seconds,
        )
        if stage == "development":
            freeze_development()
            manifest["status"] = "DEVELOPMENT_FROZEN_HELDOUT_READY"
        else:
            manifest["status"] = "COMPLETE_HELDOUT_ANALYZED"
    except Exception as exc:
        manifest["status"] = f"FAILED_{stage.upper()}_RETIRE_COHORT"
        manifest["failure"] = f"{type(exc).__name__}: {exc}"
        manifest["completed_wall_seconds"] = stage_base_seconds + (time.monotonic() - started)
        manifest["cap_remaining_seconds"] = max(
            0.0, CAP_SECONDS - manifest["completed_wall_seconds"]
        )
        _save(manifest_path, manifest)
        raise
    manifest["completed_wall_seconds"] = stage_base_seconds + (time.monotonic() - started)
    manifest["cap_remaining_seconds"] = max(0.0, CAP_SECONDS - manifest["completed_wall_seconds"])
    _save(manifest_path, manifest)
    print(json.dumps(manifest, indent=2))
    return manifest


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    run(parser.parse_args().stage)


if __name__ == "__main__":
    main()
