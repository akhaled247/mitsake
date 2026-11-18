"""Freeze the M698 runner's corrected development-freeze predicate."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
from m698_freeze_implementation import SOURCES  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    prior_path = exp / "M-698_oracle_freeze_amendment_02.json"
    correction_path = exp / "M-698_oracle_correction_amendment_03.md"
    out = exp / "M-698_oracle_freeze_amendment_03.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite oracle freeze: {out}")
    prior = json.loads(prior_path.read_text(encoding="utf-8"))
    for item in prior["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            if item["path"] != "mitsake/scripts/m698_score_actions.py":
                raise SystemExit(f"unexpected source change since amendment 02: {item['path']}")
    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_m675_information_set.py",
         "tests/test_m681_root_policy.py", "tests/test_m698_search_audit.py", "-q"],
        cwd=ENGINE, capture_output=True, text=True, timeout=180,
    )
    if tests.returncode:
        raise SystemExit(f"oracle amendment tests failed:\n{tests.stdout}\n{tests.stderr}")
    cli = subprocess.run(
        [sys.executable, "scripts/m698_score_actions.py", "--help"],
        cwd=ENGINE, capture_output=True, text=True, timeout=30,
    )
    if cli.returncode:
        raise SystemExit(f"oracle runner CLI preflight failed:\n{cli.stdout}\n{cli.stderr}")
    sources = list(SOURCES) + [
        "mitsake/scripts/m698_freeze_amendment_01.py",
        "mitsake/scripts/m698_freeze_oracle_amendment_02.py",
        "mitsake/scripts/m698_freeze_oracle_amendment_03.py",
        "ai-vault-scrabble/AI_Vault/experiments/M-698_implementation_correction_amendment_01.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-698_oracle_correction_amendment_02.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-698_oracle_correction_amendment_03.md",
    ]
    frozen = [{"path": relative, "bytes": (ROOT / relative).stat().st_size,
               "sha256": sha(ROOT / relative)} for relative in sources]
    result = {
        "experiment": "M698",
        "status": "ORACLE_EXECUTION_SOURCE_FROZEN_BEFORE_RESUMING_DEVELOPMENT",
        "amendment": 3,
        "prior_oracle_freeze_sha256": sha(prior_path),
        "correction_record_sha256": sha(correction_path),
        "frozen_files": frozen,
        "focus_tests": {"return_code": tests.returncode, "output": tests.stdout.strip()},
        "runner_cli_preflight": {"return_code": cli.returncode},
        "heldout_seed_use_status": "NONE",
        "criteria_changes": [],
    }
    result["freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": result["freeze_sha256"],
                      "focus_tests": tests.stdout.strip(),
                      "runner_cli_preflight": "PASS"}, indent=2))


if __name__ == "__main__":
    main()
