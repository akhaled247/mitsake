"""Freeze the preregistered M698 import-path correction before heldout use."""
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


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    base_path = exp / "M-698_implementation_freeze.json"
    correction_path = exp / "M-698_implementation_correction_amendment_01.md"
    tier1_path = exp / "M-698_tier1_results.json"
    output_path = exp / "M-698_implementation_freeze_amendment_01.json"
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite amended freeze: {output_path}")
    base = json.loads(base_path.read_text(encoding="utf-8"))
    allowed_corrections = {
        "mitsake/scripts/m698_score_actions.py",
        "mitsake/scripts/m698_choose_actions.py",
        "mitsake/scripts/m698_freeze_cohort.py",
    }
    for item in base["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            # The scorer is the sole code correction registered by amendment 01.
            if item["path"] not in allowed_corrections:
                raise SystemExit(f"unregistered source drift: {item['path']}")

    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_m675_information_set.py",
         "tests/test_m681_root_policy.py", "tests/test_m698_search_audit.py", "-q"],
        cwd=ENGINE, capture_output=True, text=True, timeout=180,
    )
    if tests.returncode:
        raise SystemExit(f"amendment Tier 1 tests failed:\n{tests.stdout}\n{tests.stderr}")
    tier1 = json.loads(tier1_path.read_text(encoding="utf-8"))
    if tier1.get("tier1") != "PASS":
        raise SystemExit("original native SearchAgent smoke gate did not pass")

    sources = list(SOURCES) + [
        "mitsake/scripts/m698_freeze_amendment_01.py",
        "ai-vault-scrabble/AI_Vault/experiments/M-698_implementation_correction_amendment_01.md",
    ]
    frozen = []
    for relative in sources:
        path = ROOT / relative
        frozen.append({"path": relative, "bytes": path.stat().st_size,
                       "sha256": _sha(path)})
    extension = Path(tier1["native_extension_path"])
    if _sha(extension) != tier1["native_extension_sha256"]:
        raise SystemExit("loaded native binary changed after original Tier 1")
    result = {
        "experiment": "M698",
        "status": "AMENDED_IMPLEMENTATION_FROZEN_BEFORE_HELDOUT_SEED_USE",
        "amendment": 1,
        "supersedes_for_future_execution": _sha(base_path),
        "correction_record_sha256": _sha(correction_path),
        "development_artifacts_reused_for_feasibility_only": {
            "cohort_sha256": _sha(exp / "M-698_development_cohort_freeze.json"),
            "agent_actions_sha256": _sha(exp / "M-698_development_agent_actions.json"),
            "exact_values_computed_before_correction": False,
        },
        "tier1": {
            "original_native_smoke_sha256": _sha(tier1_path),
            "correction_focus_pytest_return_code": tests.returncode,
            "correction_focus_pytest_output": tests.stdout.strip(),
        },
        "frozen_files": frozen,
        "native_extension_path": str(extension),
        "native_extension_sha256": _sha(extension),
        "unchanged_registered_seed_frames": base["seed_frames"],
        "criteria_changes": [],
        "heldout_seed_use_status": "NONE",
    }
    result["freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": result["freeze_sha256"],
                      "amended_files": ["mitsake/scripts/m698_score_actions.py",
                                        "mitsake/scripts/m698_choose_actions.py",
                                        "mitsake/scripts/m698_freeze_cohort.py"],
                      "focus_tests": tests.stdout.strip()}, indent=2))


if __name__ == "__main__":
    main()
