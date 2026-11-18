"""M724 pure-helper and inherited legality parity gate; no seeds or values."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-724_tier1_validation.json"
INPUTS = [
    EXP / "M-724_paired_root_successive_halving_preregistration.md",
    EXP / "M-724_arithmetic_amendment_01.md",
    EXP / "M-724_integrity_amendment_02.md",
    EXP / "M-723_post_disposition_three_family_slate.md",
]
TESTS = [
    ROOT / "mitsake" / "tests" / "test_m722_equal_call_screen.py",
    ROOT / "mitsake" / "tests" / "test_m723_canonical_support.py",
    ROOT / "mitsake" / "tests" / "test_m724_successive_halving.py",
    ROOT / "mitsake" / "tests" / "test_m724_candidate_support.py",
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M724 Tier1 artifact")
    if any(not path.is_file() for path in INPUTS):
        raise RuntimeError("M724 preregistration, amendment, or selected slate is missing")
    outcomes = []
    for test_path in TESTS:
        run = subprocess.run([sys.executable, "-m", "pytest", "--override-ini", "addopts=",
                              str(test_path), "-q"], cwd=ROOT / "mitsake",
                             capture_output=True, text=True)
        output = (run.stdout + run.stderr).strip()
        if run.returncode or " passed" not in output:
            raise RuntimeError(f"M724 Tier1 failed: {test_path.name}: {output}")
        outcomes.append({"path": str(test_path.relative_to(ROOT)), "output": output})
    report = {
        "experiment": "M724", "status": "PASS_PURE_HELPER_TIER1",
        "primary_family": "compute_allocation_sampling_metareasoning",
        "preregistration_sha256": sha(INPUTS[0].read_bytes()),
        "arithmetic_amendment_sha256": sha(INPUTS[1].read_bytes()),
        "three_family_slate_sha256": sha(INPUTS[2].read_bytes()),
        "focused_tests": outcomes, "fixture_or_target_seeds_used": False,
        "native_value_calls": 0,
    }
    report["tier1_sha256"] = sha(json.dumps(report, sort_keys=True, separators=(",", ":")).encode())
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "tier1_sha256": report["tier1_sha256"],
                      "tests": outcomes}, indent=2))


if __name__ == "__main__":
    main()
