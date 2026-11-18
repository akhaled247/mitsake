"""Run and persist focused M689 support/search correctness checks."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-689_tier1_results.json"
LOG = EXP / "M-689_tier1_pytest.log"


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M689 Tier 1 artifacts")
    command = [sys.executable, "-m", "pytest", "--override-ini", "addopts=", "-q",
               "tests/test_m683_information_mcts.py", "tests/test_m683_runtime.py",
               "tests/test_m688_public_search.py", "tests/test_m689_progressive_support.py"]
    result = subprocess.run(command, cwd=ENGINE, capture_output=True, text=True, timeout=240)
    output = result.stdout + result.stderr
    LOG.write_text(output, encoding="utf-8")
    match = re.search(r"(\d+) passed(?:,|\s|$)", output)
    count = int(match.group(1)) if match else None
    payload = {
        "experiment": "M689", "status": "PASS" if result.returncode == 0 and count == 16 else "FAIL",
        "return_code": result.returncode, "focused_test_count": count,
        "expected_test_count": 16, "command": command,
        "log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "checks": ["public hidden-world invariance", "native top-K value parity",
                   "progressive widening schedule", "legal rollout result"],
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M689 focused Tier 1 failed")


if __name__ == "__main__":
    main()
