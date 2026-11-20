from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-741_tier1_validation.json"


def main() -> int:
    command = [sys.executable, "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q", "tests/test_m741_event_keyed_coupling.py"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=180)
    payload = {
        "experiment": "M741",
        "stage": "Tier1 event-key primitive tests",
        "status": "PASS" if result.returncode == 0 else "FAIL",
        "return_code": result.returncode,
        "command": command,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "source_sha256": {
            "m741_coupling.py": hashlib.sha256((ROOT / "scrabble_engine" / "m741_coupling.py").read_bytes()).hexdigest(),
            "m741_fixtures.py": hashlib.sha256((ROOT / "scrabble_engine" / "m741_fixtures.py").read_bytes()).hexdigest(),
            "test_m741_event_keyed_coupling.py": hashlib.sha256((ROOT / "tests" / "test_m741_event_keyed_coupling.py").read_bytes()).hexdigest(),
        },
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "claim_scope": "primitive deterministic keying only; no Scrabble fixture, marginal-parity, variance, regret, or strength result",
    }
    ARTIFACT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "artifact": str(ARTIFACT), "stdout": result.stdout.strip()}, indent=2))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
