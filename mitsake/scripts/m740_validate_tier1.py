"""Run the preregistered M740 quota, split, and QD Tier1 tests."""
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
OUT = EXP / "M-740_tier1_results.json"
TEST = ENGINE / "tests" / "test_m740_qd.py"
EXPECTED = 5


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve() or OUT.exists():
        raise SystemExit("wrong interpreter or Tier1 artifact already exists")
    command = [str(PYTHON), "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q",
               "tests/test_m740_qd.py"]
    run = subprocess.run(command, cwd=ENGINE, capture_output=True, text=True, timeout=180)
    transcript = run.stdout + run.stderr
    match = re.search(r"(\d+) passed", transcript)
    count = int(match.group(1)) if match else None
    result = {
        "experiment": "M740", "stage": "Tier1 quota and QD correctness",
        "status": "PASS" if run.returncode == 0 and count == EXPECTED else "FAIL",
        "command": command, "exit_code": run.returncode,
        "test_count": count, "expected_test_count": EXPECTED,
        "stdout_stderr": transcript,
        "test_sha256": hashlib.sha256(TEST.read_bytes()).hexdigest(),
        "module_sha256": hashlib.sha256((ENGINE / "scrabble_engine" / "m740_qd.py").read_bytes()).hexdigest(),
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "exit_code", "test_count")}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
