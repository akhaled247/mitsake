"""Freeze the M698 exact-oracle runner correction before further evaluation."""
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
    policy_path = exp / "M-698_implementation_freeze_amendment_01.json"
    correction_path = exp / "M-698_oracle_correction_amendment_02.md"
    out = exp / "M-698_oracle_freeze_amendment_02.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite oracle freeze: {out}")
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    permitted = {"mitsake/scripts/m698_score_actions.py"}
    for item in policy["frozen_files"]:
        path = ROOT / item["path"]
        if (path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]):
            if item["path"] not in permitted:
                raise SystemExit(f"unexpected source change since amendment 01: {item['path']}")
    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_m675_information_set.py",
         "tests/test_m681_root_policy.py", "tests/test_m698_search_audit.py", "-q"],
        cwd=ENGINE, capture_output=True, text=True, timeout=180,
    )
    if tests.returncode:
        raise SystemExit(f"oracle amendment tests failed:\n{tests.stdout}\n{tests.stderr}")
    sources = list(SOURCES) + [
        "mitsake/scripts/m698_freeze_amendment_01.py",
        "mitsake/scripts/m698_freeze_oracle_amendment_02.py",
        "ai-vault-scrabble/AI_Vault/experiments/M-698_implementation_correction_amendment_01.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-698_oracle_correction_amendment_02.md",
    ]
    frozen = [{"path": relative, "bytes": (ROOT / relative).stat().st_size,
               "sha256": sha(ROOT / relative)} for relative in sources]
    result = {
        "experiment": "M698",
        "status": "ORACLE_EXECUTION_SOURCE_FROZEN_BEFORE_RESUMING_DEVELOPMENT_AND_HELDOUT",
        "amendment": 2,
        "policy_cohort_freeze_sha256": sha(policy_path),
        "correction_record_sha256": sha(correction_path),
        "frozen_files": frozen,
        "focus_tests": {"return_code": tests.returncode, "output": tests.stdout.strip()},
        "development_artifacts": {
            "cohort_freeze_sha256": sha(exp / "M-698_development_cohort_freeze.json"),
            "agent_actions_sha256": sha(exp / "M-698_development_agent_actions.json"),
            "exact_values_computed": False,
        },
        "heldout_seed_use_status": "NONE",
        "criteria_changes": [],
    }
    result["freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": result["freeze_sha256"],
                      "focused_tests": tests.stdout.strip(),
                      "oracle_source": next(item["sha256"] for item in frozen
                                             if item["path"] == "mitsake/scripts/m698_score_actions.py")},
                     indent=2))


if __name__ == "__main__":
    main()
