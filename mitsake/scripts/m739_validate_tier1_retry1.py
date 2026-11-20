"""M739 Tier 1 retry: explicit pytest summary mode after parser-only failure."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
OUT = EXP / "M-739_tier1_results_retry1.json"
TEST = ENGINE / "tests" / "test_m739_conditional_reply.py"
EXPECTED_TESTS = 9


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve() or OUT.exists():
        raise SystemExit("wrong interpreter or retry artifact already exists")
    command = [str(PYTHON), "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q",
               "tests/test_m739_conditional_reply.py"]
    completed = subprocess.run(command, cwd=ENGINE, capture_output=True, text=True, timeout=180)
    transcript = completed.stdout + completed.stderr
    match = re.search(r"(\d+) passed", transcript)
    count = int(match.group(1)) if match else None
    result = {
        "experiment": "M739", "stage": "Tier 1 focused correctness retry 1",
        "status": "PASS" if completed.returncode == 0 and count == EXPECTED_TESTS else "FAIL",
        "command": command, "exit_code": completed.returncode,
        "focused_test_count": count, "expected_test_count": EXPECTED_TESTS,
        "stdout_stderr": transcript,
        "test_sha256": hashlib.sha256(TEST.read_bytes()).hexdigest(),
        "test_module_sha256": hashlib.sha256((ENGINE / "scrabble_engine" / "m739_conditional_reply.py").read_bytes()).hexdigest(),
        "offline_module_sha256": hashlib.sha256((ENGINE / "scrabble_engine" / "m739_offline.py").read_bytes()).hexdigest(),
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "exit_code", "focused_test_count")}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
