"""Freeze M700 root-pool correctness and native arm feasibility before seeds."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-700_tier1_results.json"
LOG = EXP / "M-700_tier1_pytest.log"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M700 Tier 1 artifacts")
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    test = subprocess.run(
        [sys.executable, "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q",
         "tests/test_m700_broad_root_support.py"],
        cwd=ENGINE, env=env, capture_output=True, text=True, timeout=300,
    )
    output = test.stdout + test.stderr
    LOG.write_text(output, encoding="utf-8")
    cargo = subprocess.run(
        ["cargo", "check", "--manifest-path", "scrabble_native/Cargo.toml"],
        cwd=ENGINE, capture_output=True, text=True, timeout=300,
    )
    cargo_output = cargo.stdout + cargo.stderr
    count = 0
    import re
    match = re.search(r"(\d+) passed(?:,|\s|$)", output)
    if match:
        count = int(match.group(1))
    import scrabble_native.scrabble_native as native
    native_path = Path(native.__file__).resolve()
    payload = {
        "experiment": "M700",
        "status": "PASS" if test.returncode == 0 and count == 2 and cargo.returncode == 0 else "FAIL",
        "focused_test_return_code": test.returncode,
        "focused_test_count": count,
        "expected_focused_test_count": 2,
        "focused_test_command": [sys.executable, "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q", "tests/test_m700_broad_root_support.py"],
        "focused_test_log_sha256": sha(LOG),
        "cargo_check_return_code": cargo.returncode,
        "cargo_check_command": ["cargo", "check", "--manifest-path", "scrabble_native/Cargo.toml"],
        "cargo_check_output_sha256": hashlib.sha256(cargo_output.encode()).hexdigest(),
        "native_extension_path": str(native_path),
        "native_extension_sha256": sha(native_path),
        "python_executable": sys.executable,
        "python_version": sys.version,
        "platform": platform.platform(),
        "checks": [
            "fill-to-12 support width, deterministic ordering, seed-action preservation",
            "native control and treatment legality and full preregistered trial counts",
            "Rust crate compilation",
        ],
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M700 Tier 1 failed")


if __name__ == "__main__":
    main()
