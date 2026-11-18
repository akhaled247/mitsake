"""Run and persist focused public-observation M688 correctness validation."""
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
OUT = EXP / "M-688_tier1_results.json"
LOG = EXP / "M-688_tier1_pytest.log"


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M688 Tier 1 artifacts")
    command = [sys.executable, "-m", "pytest", "--override-ini", "addopts=", "-q",
               "tests/test_m683_information_mcts.py", "tests/test_m683_runtime.py",
               "tests/test_m688_public_search.py"]
    result = subprocess.run(command, cwd=ENGINE, capture_output=True, text=True,
                            timeout=180)
    output = result.stdout + result.stderr
    LOG.write_text(output, encoding="utf-8")
    match = re.search(r"(\d+) passed(?:,|\s|$)", output)
    count = int(match.group(1)) if match else None
    payload = {
        "experiment": "M688", "status": "PASS" if result.returncode == 0 and count == 13 else "FAIL",
        "return_code": result.returncode, "focused_test_count": count,
        "expected_test_count": 13,
        "command": command,
        "log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "hidden_world_choice_invariance": "covered by test_m688_public_search.py",
        "production_defaults_changed": False,
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M688 focused Tier 1 failed")


if __name__ == "__main__":
    main()
