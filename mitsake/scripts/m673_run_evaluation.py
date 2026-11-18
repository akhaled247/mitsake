"""One-shot, three-hour-capped M673 development/held-out evaluator supervisor."""
from __future__ import annotations

import argparse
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
FREEZER = ROOT / "scripts" / "m673_freeze.py"
EVALUATOR = ROOT / "scripts" / "m673_evaluate_cohort.py"
ANALYZER = ROOT / "scripts" / "m673_analyze.py"


def _save(path: Path, data: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def _kill_tree(process: subprocess.Popen) -> None:
    subprocess.run(
        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    process.wait()


def _remaining(manifest: dict) -> float:
    return CAP_SECONDS - float(manifest.get("completed_wall_seconds", 0.0))


def _run_one(stage: str, name: str, cmd: list[str], manifest: dict, path: Path) -> None:
    remaining = _remaining(manifest)
    if remaining <= 0:
        raise TimeoutError("M673 combined three-hour evaluation cap exhausted")
    console = EXP / f"M-673_{stage}_evaluation_console.log"
    started = time.monotonic()
    with console.open("ab") as log:
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        try:
            code = proc.wait(timeout=remaining)
        except subprocess.TimeoutExpired as exc:
            _kill_tree(proc)
            elapsed = time.monotonic() - started
            manifest["completed_wall_seconds"] = manifest.get("completed_wall_seconds", 0.0) + elapsed
            manifest["steps"].append({"name": name, "return_code": None, "timed_out": True, "wall_seconds": elapsed})
            manifest["status"] = "EVALUATION_CAP_EXCEEDED_INCOMPLETE"
            _save(path, manifest)
            raise TimeoutError(f"M673 {name} exceeded the fixed three-hour evaluation cap") from exc
    elapsed = time.monotonic() - started
    manifest["completed_wall_seconds"] = manifest.get("completed_wall_seconds", 0.0) + elapsed
    manifest["steps"].append({"name": name, "return_code": code, "timed_out": False, "wall_seconds": elapsed})
    _save(path, manifest)
    if code != 0:
        manifest["status"] = "EVALUATION_FAILED_NO_RETRY"
        _save(path, manifest)
        raise RuntimeError(f"M673 {name} failed with return code {code}; no retry")


def run(stage: str) -> None:
    from scripts.m673_freeze import verify_cohort, verify_development, verify_source

    path = EXP / "M-673_evaluation_manifest.json"
    if stage == "development":
        if path.exists():
            raise RuntimeError("M673 evaluation manifest already exists; one attempt only")
        verify_source()
        cohort = verify_cohort()
        manifest = {
            "experiment": "M673",
            "status": "DEVELOPMENT_RUNNING",
            "cap_seconds": CAP_SECONDS,
            "completed_wall_seconds": 0.0,
            "cohort_freeze_sha256": cohort["freeze_sha256"],
            "steps": [],
        }
        _save(path, manifest)
    else:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest.get("status") != "DEVELOPMENT_FROZEN_HELDOUT_READY":
            raise RuntimeError("M673 development analysis/results freeze is required before held-out evaluation")
        verify_source()
        verify_cohort()
        verify_development()
        manifest["status"] = "HELDOUT_RUNNING"
        _save(path, manifest)

    commands = [
        ("utility_evaluation", [sys.executable, str(EVALUATOR), stage]),
        ("integrity_and_analysis", [sys.executable, str(ANALYZER), stage]),
    ]
    if stage == "development":
        commands.append(("development_results_freeze", [sys.executable, str(FREEZER), "development"]))
    for name, command in commands:
        _run_one(stage, name, command, manifest, path)
    if stage == "development":
        manifest["status"] = "DEVELOPMENT_FROZEN_HELDOUT_READY"
    else:
        manifest["status"] = "COMPLETE_HELDOUT_ANALYZED"
    manifest["cap_remaining_seconds"] = _remaining(manifest)
    _save(path, manifest)
    print(json.dumps(manifest, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    run(parser.parse_args().stage)


if __name__ == "__main__":
    main()
