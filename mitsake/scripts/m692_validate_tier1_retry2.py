"""Expanded M692 Tier 1 run covering the label-release and scoring gates."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-692_tier1_retry2_results.json"
LOG = EXP / "M-692_tier1_retry2_pytest.log"


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M692 Tier 1 retry-2 artifacts")
    tests = ["tests/test_m692_public_data.py", "tests/test_m680_exact_composition.py",
             "tests/test_m679_shared_superrack.py"]
    command = [sys.executable, "-m", "pytest", "--override-ini", "addopts=",
               "-q", *tests]
    run = subprocess.run(command, cwd=ENGINE, capture_output=True, timeout=300)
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
        "experiment": "M692", "kind": "expanded pre-data Tier 1 retry 2",
        "command": command, "exit_code": run.returncode,
        "expected_test_count": 15, "observed_test_count": count,
        "status": "PASS" if run.returncode == 0 and count == 15 else "FAIL",
        "log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "checks_added": ["label-release coverage and paired-group gating",
                         "exact two-second hard stop", "Brier divide-by-27 scale"],
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M692 Tier 1 retry 2 failed; no source seeds may be reserved")


if __name__ == "__main__":
    main()
