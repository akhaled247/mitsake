"""Run and persist the focused M690 Tier 1 correctness suite exactly once."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-690_tier1_results.json"
LOG = EXP / "M-690_tier1_pytest.log"
EXPECTED = 15


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M690 Tier 1 results")
    command = [sys.executable, "-m", "pytest", "--override-ini", "addopts=", "-q",
               "tests/test_m690_allocator.py"]
    try:
        process = subprocess.run(command, cwd=ENGINE, capture_output=True, text=True,
                                 timeout=240)
        output = process.stdout + process.stderr
        exit_code = process.returncode
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        output = stdout + stderr + "\nTIMEOUT after 240 seconds\n"
        exit_code = 124
    LOG.write_text(output, encoding="utf-8")
    match = re.search(r"(\d+) passed(?:,|\s|$)", output)
    count = int(match.group(1)) if match else None
    payload = {
        "experiment": "M690", "status": "PASS" if exit_code == 0 and count == EXPECTED else "FAIL",
        "expected_test_count": EXPECTED, "observed_test_count": count,
        "exit_code": exit_code, "command": command,
        "log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "checks": [
            "fixed 24-call PSSH and UCB1 schedules",
            "native-order ties and common scenario indices",
            "sample callback and reference-result isolation",
            "public hidden-world/RNG invariance and tile conservation",
            "legal support, native max-score parity, terminal and no-play fallback",
            "reference stability/regret and frozen bootstrap analysis",
        ],
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M690 Tier 1 failed; do not reserve or use any source seeds")


if __name__ == "__main__":
    main()
