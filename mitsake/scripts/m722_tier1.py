"""Write M722 pre-reservation helper, schema, and real-fixture validation."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-722_tier1_validation.json"
PREREG = EXP / "M-722_equal_call_all_legal_screen_preregistration.md"
AMENDMENT = EXP / "M-722_preregistration_amendment_01_call_arithmetic.md"
PROBE = EXP / "M-722_runtime_probe.json"
RESERVATION = EXP / "M-722_seed_reservation.json"
COHORT = EXP / "M-722_target_cohort.json"
sys.path.insert(0, str(ROOT / "mitsake"))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M722 Tier1 artifact")
    if RESERVATION.exists() or COHORT.exists():
        raise RuntimeError("M722 Tier1 must run before any source reservation/collection")
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pbody = dict(probe)
    psha = pbody.pop("probe_sha256", None)
    if (probe.get("status") != "PASS" or psha != canonical_sha(pbody)
            or probe.get("calls") != 9856
            or probe.get("total_calls_per_preregistration_amendment_01") != 9856
            or probe.get("root_seconds", 9999) > 180
            or probe.get("fixture_scan_seconds", 9999) > 600
            or probe.get("peak_worker_rss_bytes", 999999999) > 512 * 1024 * 1024
            or probe.get("numeric_values_persisted") is not False
            or not probe.get("all_legal_python_native_order_parity")
            or not probe.get("native_legal_set_parity")
            or not probe.get("shared_discovery_worlds")
            or not probe.get("independent_validation_worlds")
            or not probe.get("board_immutable")):
        raise RuntimeError("M722 real-fixture full-path runtime/integrity gate failed")
    prereg_text = PREREG.read_text(encoding="utf-8")
    amendment_text = AMENDMENT.read_text(encoding="utf-8")
    if "Exactly 5,056 calls/root" not in prereg_text or "9,856 calls/root" not in amendment_text:
        raise RuntimeError("M722 call-arithmetic correction is not explicitly registered")
    from scrabble_engine.m722_equal_call_screen import (
        DISCOVERY_CALLS, TOTAL_CALLS, VALIDATION_WORLDS, discovery_world_counts,
    )
    alloc = {str(n): list(discovery_world_counts(n)) for n in (12, 13, 20, 191, 300)}
    if (DISCOVERY_CALLS != 4800 or VALIDATION_WORLDS != 128 or TOTAL_CALLS != 9856
            or any(sum(values) != 4800 for values in alloc.values())):
        raise RuntimeError("M722 helper does not implement the amended call budget")
    test_path = ROOT / "mitsake" / "tests" / "test_m722_equal_call_screen.py"
    test_run = subprocess.run([sys.executable, "-m", "pytest", "--override-ini", "addopts=",
                              str(test_path), "-q"],
                              cwd=ROOT / "mitsake", capture_output=True, text=True)
    test_output = (test_run.stdout + test_run.stderr).strip()
    if test_run.returncode != 0 or "10 passed" not in test_output:
        raise RuntimeError(f"M722 focused tests did not pass 10/10: {test_output}")
    report = {
        "experiment": "M722", "status": "PASS_PRE_RESERVATION", "tier": 1,
        "focused_test_file": "mitsake/tests/test_m722_equal_call_screen.py",
        "focused_tests_passed": 10,
        "focused_test_output": test_output,
        "preregistration_sha256": sha(PREREG.read_bytes()),
        "call_arithmetic_amendment_sha256": sha(AMENDMENT.read_bytes()),
        "runtime_probe_sha256": psha,
        "runtime_fixture_seed": probe["fixture_seed"],
        "runtime_calls": probe["calls"], "runtime_seconds": probe["root_seconds"],
        "runtime_peak_rss_bytes": probe["peak_worker_rss_bytes"],
        "native_full_legal_order_parity": True,
        "native_legal_set_parity": True,
        "discovery_calls_per_arm": 4800,
        "validation_worlds_per_selected_action": 128,
        "total_calls_per_root": TOTAL_CALLS,
        "allocation_examples": alloc,
        "target_seed_reservation_exists": False,
        "target_cohort_exists": False,
        "seedfree_numeric_values_persisted": False,
    }
    report["tier1_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
