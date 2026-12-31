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

RESEARCH_STAGES = ("exploration", "mechanism_development", "confirmation", "promotion")
LIGHTWEIGHT_STAGES = ("exploration", "mechanism_development")
EXPLORATION_CLAIM_LEVELS = {
    "Unverified", "Implemented", "Compiles", "Unit-tested",
    "Experimentally promising", "Inconclusive",
}
CONFIRMATION_ONLY_FLAGS = (
    "experiment_accepted", "implementation_accepted", "adoption_authorized",
    "champion_default_change", "promotion_authorized", "confirmatory_claim",
    "confirmation_claimed", "official_seeds_used",
)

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


def _nonempty_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _first_present(rec: dict, keys: tuple[str, ...]):
    for key in keys:
        value = rec.get(key)
        if value is not None and value != "" and value != [] and value != {}:
            return key, value
    return None, None


def _seed_members(value) -> set[int]:
    """Best-effort parse of seed ints/ranges from strings/lists for contamination checks."""
    out: set[int] = set()
    if isinstance(value, bool) or value is None:
        return out
    if isinstance(value, int):
        out.add(value)
        return out
    if isinstance(value, (list, tuple, set)):
        for item in value:
            out |= _seed_members(item)
        return out
    text = str(value)
    for a, b in re.findall(r"(\d+)\s*[-–]\s*(\d+)", text):
        lo, hi = int(a), int(b)
        if lo <= hi and hi - lo <= 100000:
            out.update(range(lo, hi + 1))
    for n in re.findall(r"\b\d+\b", re.sub(r"\d+\s*[-–]\s*\d+", " ", text)):
        out.add(int(n))
    return out


def _check_stage_bypass(rec: dict, stage: str) -> list[str]:
    errors: list[str] = []
    if stage not in RESEARCH_STAGES:
        return [f"research_stage invalid: {stage!r}; expected one of {list(RESEARCH_STAGES)}"]
    if stage not in LIGHTWEIGHT_STAGES:
        return errors
    for flag in CONFIRMATION_ONLY_FLAGS:
        if rec.get(flag) is True:
            errors.append(f"stage misclassification/bypass: {flag}=true requires confirmation/promotion stage")
    if rec.get("statistical") not in (None, {}, []):
        errors.append("stage misclassification/bypass: statistical block requires confirmation/promotion stage")
    if rec.get("seed_block") not in (None, {}, [], ""):
        errors.append("stage misclassification/bypass: official seed_block requires confirmation/promotion stage")
    claim_scope = str(rec.get("claim_scope") or "").lower()
    if any(tok in claim_scope for tok in ("confirm", "strength", "promotion", "adoption", "competitive")):
        errors.append(f"stage misclassification/bypass: claim_scope {rec.get('claim_scope')!r} requires confirmation/promotion stage")
    if rec.get("outcome") in ("accepted", "rejected"):
        errors.append("stage misclassification/bypass: confirmatory outcome accepted/rejected requires confirmation/promotion stage")
    claims = rec.get("claims")
    if isinstance(claims, list):
        for i, c in enumerate(claims):
            if not isinstance(c, dict):
                continue
            level = c.get("level")
            if level in CLAIM_LEVELS and level not in EXPLORATION_CLAIM_LEVELS:
                errors.append(
                    f"claims[{i}] level {level!r} requires confirmation/promotion stage; "
                    f"lightweight stages allow {sorted(EXPLORATION_CLAIM_LEVELS)}")
    return errors


def _check_lightweight_record(rec: dict, stage: str) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    if not rec.get("experiment_id") and not rec.get("id"):
        errors.append("experiment_id (or id) is required")
    if not (rec.get("date") or rec.get("recorded_at")):
        warnings.append("date/recorded_at missing; provenance will be less reproducible")
    if not _nonempty_text(rec.get("research_stage")) and rec.get("research_stage") not in LIGHTWEIGHT_STAGES:
        errors.append("research_stage must be explicitly recorded")

    # Minimum sufficient provenance: source/environment identity plus artifact references.
    prov = rec.get("provenance")
    provenance_ok = False
    if isinstance(prov, dict) and any(_nonempty_text(prov.get(k)) for k in ("revision", "source_revision", "git_revision", "environment", "worktree", "snapshot")):
        provenance_ok = True
    if any(_nonempty_text(rec.get(k)) for k in ("revision", "source_revision", "git_revision", "environment", "worktree")):
        provenance_ok = True
    if not provenance_ok:
        errors.append("provenance requires at least one of revision/source_revision/git_revision/environment/worktree/snapshot")
    artifact_key, artifacts = _first_present(rec, ("artifacts", "artifact", "evidence", "evidence_paths"))
    if not artifacts:
        errors.append("artifacts/evidence path(s) are required to understand what was investigated")
    if isinstance(artifacts, list):
        if not all(_nonempty_text(x) for x in artifacts):
            errors.append("artifacts/evidence list entries must be non-empty strings")
    elif not _nonempty_text(artifacts):
        errors.append("artifacts/evidence must be a non-empty string or list of strings")

    qkey, qval = _first_present(rec, ("question", "hypothesis", "observation", "observed_anomaly", "scientific_question"))
    if not qval:
        errors.append("question/hypothesis/observation is required")
    ikey, ival = _first_present(rec, ("investigation", "probe", "diagnostic", "method", "what_was_tried", "summary"))
    if not ival:
        errors.append("investigation/probe/method is required")
    okey, oval = _first_present(rec, ("observations", "results", "findings", "observed_behavior"))
    if not oval:
        errors.append("observations/results/findings are required")
    ukey, uval = _first_present(rec, ("uncertainty", "unresolved_uncertainties", "unresolved_questions", "limitations", "interpretation_limit"))
    if not uval:
        errors.append("uncertainty/limitations/unresolved questions are required")

    if stage == "mechanism_development":
        mk, mv = _first_present(rec, ("mechanism", "mechanism_hypothesis", "candidate_mechanism"))
        if not mv:
            errors.append("mechanism/mechanism_hypothesis is required for mechanism_development")
        ak, av = _first_present(rec, ("assumptions", "working_assumptions"))
        if not av or (isinstance(av, list) and not all(_nonempty_text(x) for x in av)):
            errors.append("working assumptions are required for mechanism_development")
        if not rec.get("next_step") and not rec.get("next_probe"):
            warnings.append("next_step/next_probe recommended to preserve development continuity")
    if stage == "exploration":
        if not rec.get("next_step") and not rec.get("next_question") and not rec.get("open_questions"):
            warnings.append("next_step/next_question recommended for exploratory follow-up")

    # Explicit privileged-information isolation.
    priv = rec.get("privileged_information")
    if priv is None and isinstance(prov, dict):
        priv = prov.get("privileged_information")
    if priv is True:
        iso = rec.get("isolation") or (prov.get("isolation") if isinstance(prov, dict) else None)
        if not _nonempty_text(iso) or not re.search(r"isolat|diagnostic|privileged", str(iso), re.I):
            errors.append("privileged_information=true requires explicit isolation/privileged-diagnostic-only declaration")
        if rec.get("claim_scope") not in (None, "exploratory_only", "mechanism_development_only", "privileged_diagnostic_only"):
            errors.append("privileged_information=true cannot carry confirmatory/production claim_scope")

    # Reconsideration requires a material difference, not blind repetition.
    reconsider_keys = ("prior_experiment_ids", "reconsidering", "failed_candidate_ids", "related_failed_ids", "prior_failure_ids")
    rk, rv = _first_present(rec, reconsider_keys)
    if rv:
        md = rec.get("material_differences") or rec.get("material_difference")
        if not md or (isinstance(md, list) and not any(_nonempty_text(x) for x in md)):
            errors.append("reconsideration references prior failure/candidate(s) but lacks material_differences")

    if rec.get("claim_scope") in (None, ""):
        warnings.append(f"claim_scope not declared; treat as {stage}_only and not confirmation")
    return errors, warnings


def _check_confirmatory_record_data(rec):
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

    st = rec.get("statistical")
    if isinstance(st, dict):
        for flag in ("heldout_touched_during_development", "outcome_conditioned",
                     "evidence_reused_from_development"):
            if st.get(flag) is True:
                errors.append(f"confirmatory evidence contamination: statistical.{flag}=true")
        dev_vals = st.get("development_seeds", rec.get("development_seeds"))
        val_seeds = st.get("independent_validation_seeds")
        if dev_vals not in (None, "", []) and val_seeds not in (None, "", []):
            overlap = _seed_members(dev_vals) & _seed_members(val_seeds)
            if overlap:
                sample = sorted(overlap)[:8]
                errors.append(
                    f"confirmatory evidence contamination: independent_validation_seeds overlap "
                    f"development_seeds ({sample}{'...' if len(overlap) > len(sample) else ''})")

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


def check_record_data(rec):
    """Stage-aware validation: lightweight exploration/development, strict confirm/promote."""
    if not isinstance(rec, dict):
        return ["record must be a JSON object"], []
    stage = rec.get("research_stage")
    if stage is None:
        # Backwards compatible: legacy records retain strict confirmation checks.
        return _check_confirmatory_record_data(rec)
    if stage not in RESEARCH_STAGES:
        return [f"research_stage invalid: {stage!r}; expected one of {list(RESEARCH_STAGES)}"], []
    if stage in LIGHTWEIGHT_STAGES:
        errors, warnings = _check_lightweight_record(rec, stage)
        errors.extend(_check_stage_bypass(rec, stage))
        return errors, warnings
    errors, warnings = _check_confirmatory_record_data(rec)
    if stage == "promotion" and rec.get("implementation_accepted") is not True:
        warnings.append("explicit promotion stage record should carry implementation_accepted=true or be paired with champion-promotion adoption artifacts")
    return errors, warnings


def cmd_check_matrix(args):
    data = load_json(args.file)
    errs = check_matrix_data(data, require_complete=args.require_complete)
    print(json.dumps({"ok": not errs, "errors": errs}, indent=2))
    return 1 if errs else 0


def cmd_check_record(args):
    rec = load_json(args.file)
    errs, warns = check_record_data(rec)
    print(json.dumps({"ok": not errs, "errors": errs, "warnings": warns,
                      "research_stage": rec.get("research_stage") if isinstance(rec, dict) else None},
                     indent=2))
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
