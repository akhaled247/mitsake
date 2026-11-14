"""Hash-gated external process-tree watchdog for M448 validation analysis."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = VAULT / "M-448_implementation_freeze.json"
WORKER = ROOT / "scripts" / "m448_m431_fresh_cohort_analysis.py"
OUTPUT = VAULT / "M-448_m431_fresh_cohort_regret_results.json"
CAP = 3600.0


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _verify() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("experiment_id") != "M-448" or frozen.get("analysis_cap_seconds") != CAP:
        raise RuntimeError("M448 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or _hash(path) != item["sha256"]:
            raise RuntimeError(f"M448 frozen input mismatch: {item['path']}")
    audit = json.loads((VAULT / "M-447_public_audit.json").read_text(encoding="utf-8"))
    if not audit.get("validation_gate", {}).get("open_m448_regret_analysis"):
        raise RuntimeError("M448 validation group gate is closed")
    return frozen


def _execution_state(enabled: bool) -> None:
    if os.name != "nt":
        raise OSError("M448 supervisor requires Windows")
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if enabled else 0x80000000):
        raise ctypes.WinError()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args(argv)
    frozen = _verify()
    if args.preflight:
        if OUTPUT.exists():
            raise RuntimeError("M448 output exists; refuse a duplicate analysis")
        print(json.dumps({"status": "PREFLIGHT_PASS",
                          "validation_rows": frozen["eligible_validation_rows"],
                          "validation_groups": frozen["eligible_validation_groups"],
                          "analysis_cap_seconds": CAP}))
        return 0
    if OUTPUT.exists():
        raise RuntimeError("M448 output exists; refuse a duplicate analysis")
    _execution_state(True)
    proc = None
    try:
        proc = subprocess.Popen([sys.executable, str(WORKER)], cwd=REPO,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        try:
            output, _ = proc.communicate(timeout=CAP)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                           capture_output=True, text=True, timeout=30, check=False)
            output, _ = proc.communicate(timeout=30)
            if output:
                sys.stdout.write(output)
            print("M448_ANALYSIS_PROCESS_TREE_TIMEOUT", file=sys.stderr)
            return 124
        if output:
            sys.stdout.write(output)
        return int(proc.returncode)
    except KeyboardInterrupt:
        if proc is not None and proc.poll() is None:
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                           capture_output=True, text=True, timeout=30, check=False)
            proc.communicate(timeout=30)
        return 130
    finally:
        _execution_state(False)


if __name__ == "__main__":
    raise SystemExit(main())
