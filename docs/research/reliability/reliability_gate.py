#!/usr/bin/env python3
"""Deterministic verification gates for Mitsake research (stdlib only).

Subcommands:
  check-matrix <matrix.json> [--require-complete]
  check-record <record.json>
  audit-diff --repo <path> --base <git-ref> [--justification <file>]

These scripts enforce evidence-backed claims and test/regression preservation.
They do not call an LLM, network, or modify engine files (audit-diff is read-only;
check-* are read-only).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

CLAIM_LEVELS = [
    "Unverified",
    "Implemented",
    "Compiles",
    "Unit-tested",
    "Regression-tested",
    "Independently verified",
    "Experimentally promising",
    "Statistically validated",
    "Inconclusive",
]

REQUIRED_ROW_FIELDS = [
    "id",
    "requirement",
    "expected_behavior",
    "invariant",
    "failure_mode",
    "implementation_location",
    "test_or_verification",
    "expected_result",
    "acceptance_criterion",
    "error_and_boundary_cases",
]

EVIDENCE_LEVELS = {
    "Compiles",
    "Unit-tested",
    "Regression-tested",
    "Independently verified",
    "Statistically validated",
}


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_matrix_data(matrix, require_complete=False):
    errors = []
    rows = matrix.get("requirements") if isinstance(matrix, dict) else matrix
    if not isinstance(rows, list) or not rows:
        return ["matrix must contain a non-empty 'requirements' list"]
    seen = set()
    for i, row in enumerate(rows):
        loc = f"requirements[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{loc} must be an object")
            continue
        rid = row.get("id")
        if not rid or not isinstance(rid, str):
            errors.append(f"{loc}.id missing")
        elif rid in seen:
            errors.append(f"{loc}.id duplicate: {rid}")
        else:
            seen.add(rid)
        for key in REQUIRED_ROW_FIELDS:
            val = row.get(key)
            if val is None or (isinstance(val, str) and not val.strip()) or (isinstance(val, list) and not val):
                errors.append(f"{loc}.{key} is required and non-empty")
        cert = row.get("certification")
        if require_complete:
            if not isinstance(cert, dict):
                errors.append(f"{loc} ({rid}) lacks certification evidence")
            else:
                for key in ("command", "artifact", "result", "revision"):
                    if not cert.get(key):
                        errors.append(f"{loc} ({rid}) certification missing {key}")
                if cert.get("exit_code") != 0:
                    errors.append(f"{loc} ({rid}) certification exit_code must be 0")
                if cert.get("status", "certified") not in ("certified", "verified"):
                    errors.append(f"{loc} ({rid}) certification status must be certified/verified")
        elif cert is not None:
            if isinstance(cert, dict):
                for key in ("command", "artifact", "result", "revision"):
                    if not cert.get(key):
                        errors.append(f"{loc} ({rid}) certification missing {key}")
                if cert.get("exit_code") != 0:
                    errors.append(f"{loc} ({rid}) certification exit_code must be 0")
            else:
                errors.append(f"{loc} ({rid}) certification must be an object")
    return errors


def check_record_data(rec):
    errors = []
    warnings = []
    if not isinstance(rec, dict):
        return ["record must be a JSON object"], warnings
    if not rec.get("experiment_id"):
        errors.append("experiment_id is required")
    if not rec.get("revision"):
        errors.append("revision is required")
    tier = rec.get("risk_tier")
    if tier not in (0, 1, 2, 3):
        errors.append("risk_tier must be 0, 1, 2, or 3")
        tier = 0
    if "verified_after_final_edit" not in rec:
        errors.append("verified_after_final_edit must be explicitly true/false")
    rev = rec.get("revision")

    claims = rec.get("claims")
    if not isinstance(claims, list) or not claims:
        errors.append("claims must be a non-empty list")
        claims = []
    for i, c in enumerate(claims):
        loc = f"claims[{i}]"
        if not isinstance(c, dict):
            errors.append(f"{loc} must be an object")
            continue
        level = c.get("level")
        if level not in CLAIM_LEVELS:
            errors.append(f"{loc}.level invalid: {level!r}")
            continue
        if not c.get("text"):
            errors.append(f"{loc}.text is required")
        if level == "Unverified":
            continue
        ev = c.get("evidence")
        if not isinstance(ev, dict):
            errors.append(f"{loc} ({level}) requires evidence object")
            continue
        for key in ("command", "artifact", "result", "revision"):
            if not ev.get(key):
                errors.append(f"{loc} ({level}) evidence missing {key}")
        if "exit_code" not in ev:
            errors.append(f"{loc} ({level}) evidence missing exit_code")
        if level in EVIDENCE_LEVELS:
            if ev.get("exit_code") != 0:
                errors.append(f"{loc} ({level}) evidence exit_code must be 0")
            if ev.get("revision") != rev:
                errors.append(f"{loc} ({level}) evidence revision {ev.get('revision')!r} != record revision {rev!r} (stale evidence)")
            if rec.get("verified_after_final_edit") is not True:
                errors.append(f"{loc} ({level}) requires verified_after_final_edit=true")
        if level == "Statistically validated":
            st = rec.get("statistical")
            if not isinstance(st, dict):
                errors.append("Statistically validated claim requires statistical object")
            else:
                for key in ("primary_metric", "effect_size", "ci_low", "ci_high", "independent_validation_seeds", "preregistered", "stopping_rule"):
                    if key not in st:
                        errors.append(f"statistical.{key} is required")
                if st.get("preregistered") is not True:
                    errors.append("statistical.preregistered must be true")
                if not st.get("independent_validation_seeds"):
                    errors.append("statistical.independent_validation_seeds must be non-empty")
                if st.get("outcome") not in ("accepted", "rejected", "inconclusive"):
                    errors.append("statistical.outcome must be accepted/rejected/inconclusive")

    if tier >= 1:
        if rec.get("regression_test_changes"):
            for j, change in enumerate(rec.get("regression_test_changes") or []):
                if not isinstance(change, dict) or not str(change.get("justification", "")).strip():
                    errors.append(f"regression_test_changes[{j}] requires a specific technical justification")
        diff_audit = rec.get("diff_audit")
        if not isinstance(diff_audit, dict):
            errors.append(f"tier {tier} record requires diff_audit object (unjustified_changes must be empty)")
        else:
            if diff_audit.get("unjustified_changes"):
                errors.append("diff_audit.unjustified_changes must be empty before acceptance")

    if tier >= 2:
        matrix = rec.get("requirements_matrix")
        if isinstance(matrix, str):
            try:
                matrix = load_json(matrix)
            except Exception as exc:
                errors.append(f"requirements_matrix could not be read: {exc}")
                matrix = None
        if isinstance(matrix, (dict, list)):
            merrs = check_matrix_data(matrix, require_complete=True)
            errors.extend(f"requirements_matrix: {e}" for e in merrs)
        else:
            inline = rec.get("requirements")
            if isinstance(inline, list) and inline:
                merrs = check_matrix_data({"requirements": inline}, require_complete=True)
                errors.extend(f"requirements: {e}" for e in merrs)
            else:
                errors.append(f"tier {tier} requires a complete requirements matrix (file or inline list)")
        disc = rec.get("test_discrimination")
        if not isinstance(disc, list) or not disc:
            errors.append(f"tier {tier} requires test_discrimination entries")
        else:
            for j, d in enumerate(disc):
                if not isinstance(d, dict) or d.get("reproduced") is not True:
                    errors.append(f"test_discrimination[{j}] must document a reproduced incorrect implementation (reproduced=true)")
                for key in ("id", "incorrect_implementation", "observed_failure"):
                    if not isinstance(d, dict) or not d.get(key):
                        errors.append(f"test_discrimination[{j}].{key} required")
        review = rec.get("review")
        if not isinstance(review, dict) or review.get("type") in (None, "", "none"):
            errors.append(f"tier {tier} requires review object with type fresh_context/independent/adversarial")
        else:
            if "findings" not in review:
                errors.append("review.findings list is required (may be empty)")
            if review.get("type") == "fresh_context" and not review.get("packet"):
                warnings.append("fresh_context review has no packet description")

    if tier >= 3:
        review = rec.get("review") if isinstance(rec.get("review"), dict) else {}
        if review.get("type") not in ("fresh_context", "independent", "adversarial"):
            errors.append("tier 3 requires fresh_context/independent/adversarial review")
        if not rec.get("adversarial_testing"):
            errors.append("tier 3 requires adversarial_testing entries or explicit no-failure scope report")
        if any(c.get("level") == "Statistically validated" for c in claims):
            st = rec.get("statistical") or {}
            if not st.get("confirmatory_validation"):
                errors.append("tier 3 strength claim requires statistical.confirmatory_validation=true")
            if st.get("confirmatory_validation") is False:
                errors.append("tier 3 strength claim requires confirmatory validation")

    if rec.get("implementation_accepted") is True:
        if tier >= 1 and rec.get("verified_after_final_edit") is not True:
            errors.append("implementation_accepted requires verified_after_final_edit=true")
        if any(c.get("level") == "Unverified" for c in claims):
            errors.append("implementation_accepted cannot rely on Unverified claim")
    if rec.get("experiment_accepted") is True:
        if rec.get("outcome") not in ("accepted", "rejected", "inconclusive"):
            errors.append("experiment_accepted requires explicit outcome")
        if not rec.get("raw_results_artifact"):
            errors.append("experiment_accepted requires raw_results_artifact")
    return errors, warnings


def cmd_check_matrix(args):
    data = load_json(args.file)
    errs = check_matrix_data(data, require_complete=args.require_complete)
    print(json.dumps({"ok": not errs, "errors": errs}, indent=2))
    return 1 if errs else 0


def cmd_check_record(args):
    rec = load_json(args.file)
    errs, warns = check_record_data(rec)
    print(json.dumps({"ok": not errs, "errors": errs, "warnings": warns}, indent=2))
    return 1 if errs else 0


def test_path(path):
    p = path.replace("\\", "/")
    base = p.rsplit("/", 1)[-1]
    if base.startswith("test_") and base.endswith(".py"):
        return True
    if base.endswith("_test.py") or base.endswith("_test.rs"):
        return True
    if "/tests/" in "/" + p and base.endswith((".py", ".rs")):
        return True
    return False


def cmd_audit_diff(args):
    repo = str(Path(args.repo).resolve())
    base = args.base
    findings = []

    def git(*gargs):
        r = subprocess.run(["git", "-C", repo, *gargs], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"git {' '.join(gargs)} failed: {r.stderr.strip()}")
        return r.stdout

    name_status = git("diff", "--name-status", base, "--")
    deleted_tests = []
    for line in name_status.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].startswith("D") and test_path(parts[1]):
            deleted_tests.append(parts[1])
    diff = git("diff", "--unified=0", base, "--")
    current_file = None
    removed_asserts = []
    added_skips = []
    removed_tests = []
    benchmark_files = []
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:].strip()
            if re.search(r"benchmark|bench_|macondo_panel|benchmark-seeds", current_file, re.I):
                if current_file not in benchmark_files:
                    benchmark_files.append(current_file)
        elif line.startswith("--- a/"):
            continue
        elif line.startswith("-") and not line.startswith("---"):
            body = line[1:]
            if re.search(r"\bassert\b|assert!|assert_eq!|assert_ne!|pytest\.raises|#\[should_panic\]", body):
                removed_asserts.append((current_file, body.strip()))
            if re.search(r"^\s*def\s+test_|^\s*#\[test\]", body):
                removed_tests.append((current_file, body.strip()))
        elif line.startswith("+") and not line.startswith("+++"):
            body = line[1:]
            if re.search(r"pytest\.mark\.skip|pytest\.skip\(|@unittest\.skip|#\[ignore\]|\.skip\(", body):
                added_skips.append((current_file, body.strip()))
    if deleted_tests:
        findings.append({"type": "deleted_test_files", "items": deleted_tests})
    if removed_asserts:
        findings.append({"type": "removed_assertions", "count": len(removed_asserts), "examples": removed_asserts[:15]})
    if removed_tests:
        findings.append({"type": "removed_tests", "count": len(removed_tests), "examples": removed_tests[:15]})
    if added_skips:
        findings.append({"type": "added_skips", "items": added_skips[:15]})
    if benchmark_files:
        findings.append({"type": "benchmark_or_reference_condition_touched", "items": benchmark_files})
    justification = ""
    if args.justification:
        justification = Path(args.justification).read_text(encoding="utf-8", errors="replace").strip()
    justified = bool(justification)
    result = {
        "base": base,
        "findings": findings,
        "justified": justified,
        "justification_file": args.justification,
        "unjustified_changes": [] if (not findings or justified) else findings,
    }
    print(json.dumps(result, indent=2))
    if findings and not justified:
        return 2
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check-matrix")
    p.add_argument("file")
    p.add_argument("--require-complete", action="store_true")
    p.set_defaults(func=cmd_check_matrix)
    p = sub.add_parser("check-record")
    p.add_argument("file")
    p.set_defaults(func=cmd_check_record)
    p = sub.add_parser("audit-diff")
    p.add_argument("--repo", default=".")
    p.add_argument("--base", required=True)
    p.add_argument("--justification", default=None)
    p.set_defaults(func=cmd_audit_diff)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
