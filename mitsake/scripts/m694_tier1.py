"""Run the preregistered focused M694 correctness suite once."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
TESTS = ["tests/test_m694_decision_value.py",
         "tests/test_m683_information_mcts.py",
         "tests/test_m683_runtime.py"]


def main() -> None:
    retry = len(sys.argv) == 2 and sys.argv[1] == "retry1"
    if len(sys.argv) > 2 or (len(sys.argv) == 2 and not retry):
        raise SystemExit("usage: m694_tier1.py [retry1]")
    suffix = "_retry1" if retry else ""
    OUT = EXP / f"M-694_tier1_results{suffix}.json"
    LOG = EXP / f"M-694_tier1_pytest{suffix}.log"
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M694 Tier 1 artifacts")
    command = [sys.executable, "-m", "pytest", "--override-ini", "addopts=", "-q", *TESTS]
    run = subprocess.run(command, cwd=ENGINE, capture_output=True, timeout=600)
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
        "experiment": "M694", "kind": "focused pre-data Tier 1",
        "command": command, "exit_code": run.returncode,
        "expected_test_count": 14, "observed_test_count": count,
        "status": "PASS" if run.returncode == 0 and count == 14 else "FAIL",
        "log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "source_seeds_used": False,
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M694 Tier 1 failed; no source seeds may be reserved")


if __name__ == "__main__":
    main()
