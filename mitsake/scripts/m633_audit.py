"""Audit M633 frozen inputs and runtime outputs without re-evaluating results."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    freeze_path = VAULT / "M-633_runtime_freeze.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    checks = {}
    for name, item in freeze["files"].items():
        path = Path(item["path"])
        checks[f"frozen_file:{name}"] = sha256(path) == item["sha256"]

    original_harness = ROOT / "mitsake/scripts/m603_streaming_reply_microbench.py"
    exact_harness = ROOT / "mitsake/scripts/m633_streaming_reply_microbench_t4.py"
    old, new = b"M-603_microbench_results.json", b"M-633_runtime_t4_results.json"
    checks["exact_harness_diff_is_output_path_only"] = (
        original_harness.read_bytes().count(old) == 1
        and exact_harness.read_bytes() == original_harness.read_bytes().replace(old, new)
    )

    fixtures = json.loads((VAULT / "M-603_reply_fixtures.json").read_text(encoding="utf-8"))
    results = json.loads((VAULT / "M-633_runtime_t4_results.json").read_text(encoding="utf-8"))
    old_results = json.loads((VAULT / "M-603_microbench_results.json").read_text(encoding="utf-8"))
    checks["fixture_hash_matches_frozen_runtime_output"] = (
        results["fixture_sha256"] == sha256(VAULT / "M-603_reply_fixtures.json")
    )
    checks["all_12_fixtures_and_legal_counts_match"] = (
        len(results["positions"]) == 12
        and len(fixtures["fixtures"]) == 12
        and all(
            row["legal_moves"] == fixture["legal_moves"]
            for row, fixture in zip(results["positions"], fixtures["fixtures"])
        )
    )
    checks["gate_recomputed_from_registered_thresholds"] = (
        results["hypothesis_gate_passed"]
        == (results["overall_median_ratio"] <= 0.75 and results["improved_positions"] >= 8)
    )
    checks["historical_M603_result_unchanged"] = (
        results["fixture_sha256"] == old_results["fixture_sha256"]
        and old_results["overall_median_ratio"] == 0.7765221659031434
    )
    report = {
        "experiment_id": "M-633",
        "integrity": "PASS" if all(checks.values()) else "FAIL",
        "strict_t4_runtime_gate": results["hypothesis_gate_passed"],
        "checks": checks,
    }
    output = VAULT / "M-633_runtime_integrity_audit.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": report["integrity"], "checks": len(checks), "output": str(output)}))
    if report["integrity"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
