"""Validate M723 parity contract and seed-free full-path fixture before reservation."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-723_tier1_validation.json"
PREREG = EXP / "M-723_canonical_all_legal_screen_preregistration.md"
SLATE = EXP / "M-722_post_disposition_three-family_slate.md"
PROBE = EXP / "M-723_runtime_probe.json"
RESERVATION = EXP / "M-723_seed_reservation.json"
COHORT = EXP / "M-723_target_cohort.json"
M722_FAILURE = EXP / "M-722_protocol_failure.json"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M723 Tier1 artifact")
    if RESERVATION.exists() or COHORT.exists():
        raise RuntimeError("M723 Tier1 must precede target seed reservation/collection")
    failure = json.loads(M722_FAILURE.read_text(encoding="utf-8")); fbody = dict(failure)
    fsha = fbody.pop("failure_sha256", None)
    if (failure.get("status") != "FAIL_STOP_INTEGRITY" or fsha != canonical_sha(fbody)
            or failure.get("native_depth2_value_calls") != 0):
        raise RuntimeError("M723 must link the verified M722 pre-value failure record")
    probe = json.loads(PROBE.read_text(encoding="utf-8")); pbody = dict(probe)
    psha = pbody.pop("probe_sha256", None)
    parity = probe.get("parity_checks", {})
    if (probe.get("status") != "PASS" or psha != canonical_sha(pbody)
            or probe.get("calls") != 9856 or probe.get("root_seconds", 9999) > 180
            or probe.get("fixture_scan_seconds", 99999) > 600
            or probe.get("peak_worker_rss_bytes", 999999999) > 512 * 1024 * 1024
            or probe.get("numeric_values_persisted") is not False
            or not parity.get("passed")
            or not parity.get("python_rust_legal_sets_equal")
            or not parity.get("rust_full_ranked_covers_legal")
            or not parity.get("rust_shortlist_is_full_order_prefix")
            or not probe.get("shared_discovery_worlds")
            or not probe.get("independent_validation_worlds")
            or not probe.get("board_immutable")):
        raise RuntimeError("M723 seed-free runtime/parity gate failed")
    test_paths = [ROOT / "mitsake" / "tests" / "test_m722_equal_call_screen.py",
                  ROOT / "mitsake" / "tests" / "test_m723_canonical_support.py"]
    test_runs = []
    for test_path in test_paths:
        run = subprocess.run([sys.executable, "-m", "pytest", "--override-ini", "addopts=",
                              str(test_path), "-q"], cwd=ROOT / "mitsake",
                             capture_output=True, text=True)
        output = (run.stdout + run.stderr).strip()
        expected = "10 passed" if test_path.name.startswith("test_m722") else "4 passed"
        if run.returncode != 0 or expected not in output:
            raise RuntimeError(f"M723 focused Tier1 failed for {test_path.name}: {output}")
        test_runs.append({"path": str(test_path.relative_to(ROOT)), "passed": expected,
                          "output": output})
    report = {
        "experiment": "M723", "status": "PASS_PRE_RESERVATION", "tier": 1,
        "preregistration_sha256": sha(PREREG.read_bytes()),
        "three_family_slate_sha256": sha(SLATE.read_bytes()),
        "m722_failure_sha256": fsha, "runtime_probe_sha256": psha,
        "runtime_fixture_seed": probe["fixture_seed"], "runtime_calls": probe["calls"],
        "runtime_seconds": probe["root_seconds"],
        "separate_parity_conditions": parity,
        "focused_tests": test_runs,
        "target_seed_reservation_exists": False, "target_cohort_exists": False,
        "seedfree_numeric_values_persisted": False,
    }
    report["tier1_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "tier1_sha256": report["tier1_sha256"],
                      "runtime_seconds": report["runtime_seconds"],
                      "focused_tests": [item["passed"] for item in test_runs]}, indent=2))


if __name__ == "__main__":
    main()
