"""Tier 1 for M701 collector repair; preserves the original attempt artifacts."""
from __future__ import annotations
import hashlib, json, os, platform, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-701_retry1_tier1_results.json"
LOG = EXP / "M-701_retry1_tier1_pytest.log"
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M701 retry1 Tier 1 artifacts")
    env = os.environ.copy(); env["SCRABBLE_ENGINE"] = "rust"
    command = [sys.executable, "-m", "pytest", "--tb=line", "--override-ini", "addopts=", "-q",
               "tests/test_m700_broad_root_support.py", "tests/test_m701_collector.py"]
    test = subprocess.run(command, cwd=ENGINE, env=env, capture_output=True, text=True, timeout=300)
    output = test.stdout + test.stderr; LOG.write_text(output, encoding="utf-8")
    match = re.search(r"(\d+) passed(?:,|\s|$)", output); count = int(match.group(1)) if match else 0
    cargo_command = ["cargo", "check", "--manifest-path", "scrabble_native/Cargo.toml"]
    cargo = subprocess.run(cargo_command, cwd=ENGINE, capture_output=True, text=True, timeout=300)
    cargo_output = cargo.stdout + cargo.stderr
    payload = {
        "experiment": "M701 retry1", "status": "PASS" if test.returncode == 0 and count == 6 and cargo.returncode == 0 else "FAIL",
        "focused_test_return_code": test.returncode, "focused_test_count": count,
        "expected_focused_test_count": 6, "focused_test_command": command,
        "focused_test_log_sha256": sha(LOG), "cargo_check_return_code": cargo.returncode,
        "cargo_check_command": cargo_command,
        "cargo_check_output_sha256": hashlib.sha256(cargo_output.encode()).hexdigest(),
        "python_executable": sys.executable, "python_version": sys.version,
        "platform": platform.platform(), "seed_frame": [7010301, 7010320],
        "checks": ["M700 native telemetry and candidate parity cases", "M701 root ID letter-index formatting",
                    "fresh retry seed-frame assertion", "Rust crate compilation"],
    }
    payload["result_sha256"] = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS": raise SystemExit("M701 retry1 Tier 1 failed")
if __name__ == "__main__": main()
