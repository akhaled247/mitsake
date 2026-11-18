"""Integrity-first exact M675 result summary and dev-to-heldout gate."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
from m675_run import verify_freezes


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hash_manifest(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("freeze_sha256")
    actual = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if actual != recorded:
        raise RuntimeError(f"hash mismatch: {path.name}")
    payload["freeze_sha256"] = recorded
    return payload


def as_fraction(item: dict) -> Fraction:
    return Fraction(item["numerator"], item["denominator"])


def analyze(stage: str) -> None:
    frozen, cohort_freeze = verify_freezes()
    if stage == "heldout":
        dev_freeze = verify_hash_manifest(EXP / "M-675_development_analysis_freeze.json")
        if dev_freeze["analysis_source_freeze_sha256"] != frozen["freeze_sha256"] or dev_freeze["cohort_freeze_sha256"] != cohort_freeze["freeze_sha256"]:
            raise RuntimeError("development gate does not match current frozen inputs")
        if not dev_freeze["continue_to_heldout"]:
            raise RuntimeError("development exact/oracle gate failed; heldout remains sealed")
        oracle_path = EXP / "M-675_development_oracle_audit_v7.json"
        if sha(oracle_path) != dev_freeze["oracle_audit_sha256"]:
            raise RuntimeError("development oracle audit changed after freeze")
    result_path = EXP / f"M-675_{stage}_exact_results_v7.json"
    if not result_path.exists():
        raise FileNotFoundError(result_path)
    raw = result_path.read_bytes()
    result = json.loads(raw)
    if not result.get("complete"):
        raise RuntimeError("M675 stage collection is incomplete")
    if result["analysis_source_freeze_sha256"] != frozen["freeze_sha256"] or result["cohort_freeze_sha256"] != cohort_freeze["freeze_sha256"]:
        raise RuntimeError("M675 result provenance mismatch")
    expected = cohort_freeze["selected"][stage]
    got = {(r["source_seed"], r["turn_index"]) for r in result["results"]}
    required = {(r["source_seed"], r["turn_index"]) for r in expected}
    if got != required:
        raise RuntimeError("M675 result rows do not match frozen selected fixtures")
    for row in result["results"]:
        if row["status"] == "EXACT" and as_fraction(row["gap"]) < 0:
            raise RuntimeError("clairvoyant upper-bound invariant failed")
    exact = [r for r in result["results"] if r["status"] == "EXACT"]
    gaps = [as_fraction(r["gap"]) for r in exact]
    summary = {
        "experiment": "M675", "stage": stage,
        "analysis_source_freeze_sha256": frozen["freeze_sha256"],
        "cohort_freeze_sha256": cohort_freeze["freeze_sha256"],
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "selected_fixtures": len(expected), "exact_fixtures": len(exact),
        "resource_or_oracle_failures": [
            {"source_seed": r["source_seed"], "turn_index": r["turn_index"], "status": r["status"], "failure": r.get("failure")}
            for r in result["results"] if r["status"] != "EXACT"
        ],
        "exact_gap_points": [float(g) for g in gaps],
        "mean_exact_gap_points_descriptive": float(sum(gaps, Fraction()) / len(gaps)) if gaps else None,
        "interpretation": "selected-fixture diagnostic only; no strength or population inference",
    }
    report_path = EXP / f"M-675_{stage}_analysis_v7.json"
    report_path.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if stage == "development":
        oracle_path = EXP / "M-675_development_oracle_audit_v7.json"
        oracle = json.loads(oracle_path.read_text(encoding="utf-8"))
        if (not oracle.get("complete") or not oracle.get("all_exact_matches")
                or oracle.get("analysis_source_freeze_sha256") != frozen["freeze_sha256"]
                or oracle.get("cohort_freeze_sha256") != cohort_freeze["freeze_sha256"]):
            raise RuntimeError("independent development oracle has not verified every selected root")
        freeze_payload = {
            "experiment": "M675", "stage": "development analysis freeze",
            "analysis_source_freeze_sha256": frozen["freeze_sha256"],
            "cohort_freeze_sha256": cohort_freeze["freeze_sha256"],
            "results_sha256": summary["results_sha256"],
            "report_sha256": sha(report_path),
            "oracle_audit_sha256": sha(oracle_path),
            "exact_fixtures": len(exact),
            "selected_fixtures": len(expected),
            "continue_to_heldout": len(exact) == len(expected),
        }
        encoded = json.dumps(freeze_payload, sort_keys=True, separators=(",", ":")).encode()
        freeze_payload["freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
        freeze_path = EXP / "M-675_development_analysis_freeze.json"
        if freeze_path.exists():
            raise FileExistsError(f"refusing to replace {freeze_path}")
        freeze_path.write_text(json.dumps(freeze_payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    analyze(parser.parse_args().stage)


if __name__ == "__main__":
    main()
