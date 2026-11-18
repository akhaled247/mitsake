"""Run and persist the focused M691 mechanism/correctness suite once."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-691_tier1_results.json"
LOG = EXP / "M-691_tier1_pytest.log"
TEST = ENGINE / "tests/test_m691_voc.py"


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite one-shot M691 Tier 1 artifacts")
    command = [sys.executable, "-m", "pytest", "--override-ini", "addopts=",
               "-q", str(TEST)]
    run = subprocess.run(command, cwd=ENGINE, capture_output=True, timeout=120)
    output = (run.stdout + run.stderr).decode("utf-8", errors="replace")
    LOG.write_text(output, encoding="utf-8")
    count = 0
    for line in output.splitlines():
        if " passed" in line:
            try:
                count = int(line.strip().split()[0])
            except (ValueError, IndexError):
                pass
    payload = {
        "experiment": "M691", "kind": "pre-data paired-scenario VOC Tier 1",
        "command": command, "exit_code": run.returncode,
        "expected_test_count": 6, "observed_test_count": count,
        "status": "PASS" if run.returncode == 0 and count == 6 else "FAIL",
        "log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "checks": [
            "finite nonnegative VOC estimate",
            "complete paired-scenario callback sequence",
            "minimum sample count and fixed budget",
            "invalid reward and budget rejection",
        ],
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M691 Tier 1 failed; no synthetic outcomes may be generated")


if __name__ == "__main__":
    main()
