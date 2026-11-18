"""Validate M701 per-candidate native rollout-cost telemetry before local roots."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-701_tier1_results.json"
LOG = EXP / "M-701_tier1_pytest.log"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M701 Tier 1 artifacts")
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    command = [sys.executable, "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q",
               "tests/test_m700_broad_root_support.py"]
    test = subprocess.run(command, cwd=ENGINE, env=env, capture_output=True,
                          text=True, timeout=300)
    output = test.stdout + test.stderr
    LOG.write_text(output, encoding="utf-8")
    match = re.search(r"(\d+) passed(?:,|\s|$)", output)
    count = int(match.group(1)) if match else 0
    cargo_command = ["cargo", "check", "--manifest-path", "scrabble_native/Cargo.toml"]
    cargo = subprocess.run(cargo_command, cwd=ENGINE, capture_output=True,
                           text=True, timeout=300)
    cargo_output = cargo.stdout + cargo.stderr
    import scrabble_native.scrabble_native as native
    native_path = Path(native.__file__).resolve()
    payload = {
        "experiment": "M701", "status": "PASS" if test.returncode == 0 and count == 4 and cargo.returncode == 0 else "FAIL",
        "focused_test_return_code": test.returncode, "focused_test_count": count,
        "expected_focused_test_count": 4, "focused_test_command": command,
        "focused_test_log_sha256": sha(LOG), "cargo_check_return_code": cargo.returncode,
        "cargo_check_command": cargo_command,
        "cargo_check_output_sha256": hashlib.sha256(cargo_output.encode()).hexdigest(),
        "native_extension_path": str(native_path), "native_extension_sha256": sha(native_path),
        "python_executable": sys.executable, "python_version": sys.version,
        "platform": platform.platform(),
        "checks": [
            "M700 Rust/Python fixed-eight candidate identity/order parity",
            "native control and broad treatment legal moves and complete trial counts",
            "per-candidate elapsed-time vector length equals completed full trials",
            "shared-rack-world path emits per-action timing for every completed rollout",
            "Rust crate compilation",
        ],
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M701 Tier 1 failed")


if __name__ == "__main__":
    main()
