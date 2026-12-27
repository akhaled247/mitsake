"""Deterministic closure/coverage checker for the foundational remediation register."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTER = ROOT / "docs/research/foundation/REMEDIATION_REGISTER.json"
STATUSES = {
    "PENDING", "INVESTIGATING", "CONFIRMED", "IN_PROGRESS", "AWAITING_VERIFICATION",
    "RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED", "NOT_APPLICABLE_VERIFIED",
    "DEFERRED_WITH_JUSTIFICATION", "BLOCKED", "REGRESSION_DETECTED",
}
REQUIRED_ITEM_FIELDS = (
    "id", "title", "requirement", "source_evidence", "affected_subsystem",
    "production_reachability", "severity", "owner", "dependencies", "status",
    "acceptance_criteria", "verification_procedure", "implementation_evidence",
    "independent_verification_evidence", "remaining_uncertainty",
    "regression_protection", "closure_or_deferral_justification",
)
REQUIRED_SUBSYSTEM_FIELDS = (
    "id", "name", "critical_invariants", "principal_dependencies",
    "verification_coverage", "unresolved_risks", "production_relevance",
    "owner", "status",
)


def main() -> int:
    if not REGISTER.is_file():
        print(json.dumps({"ok": False, "errors": ["register missing"]}))
        return 2
    data = json.loads(REGISTER.read_text(encoding="utf-8"))
    errors: list[str] = []
    if data.get("schema") != "mitsake-foundational-remediation-register/v1":
        errors.append("schema mismatch")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items missing/empty")
        items = []
    ids: set[str] = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"item[{index}] not object")
            continue
        missing = [field for field in REQUIRED_ITEM_FIELDS if field not in item]
        if missing:
            errors.append(f"{item.get('id', index)} missing fields {missing}")
        ident = item.get("id")
        if not isinstance(ident, str) or not ident:
            errors.append(f"item[{index}] missing id")
        elif ident in ids:
            errors.append(f"duplicate id {ident}")
        else:
            ids.add(ident)
        if item.get("status") not in STATUSES:
            errors.append(f"{ident}: invalid status {item.get('status')!r}")
        if item.get("status") in {"RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED", "NOT_APPLICABLE_VERIFIED"}:
            if not item.get("implementation_evidence") and not item.get("closure_or_deferral_justification"):
                errors.append(f"{ident}: closed without implementation evidence/justification")
            if not item.get("independent_verification_evidence"):
                errors.append(f"{ident}: closed without independent verification evidence")
        if item.get("status") == "DEFERRED_WITH_JUSTIFICATION" and not item.get("closure_or_deferral_justification"):
            errors.append(f"{ident}: deferred without justification")
    for index, item in enumerate(items):
        for dep in item.get("dependencies", []):
            if dep not in ids:
                errors.append(f"{item.get('id')}: missing dependency {dep}")
    subsystems = data.get("subsystems", [])
    seen_subsystems: set[str] = set()
    for index, sub in enumerate(subsystems):
        missing = [field for field in REQUIRED_SUBSYSTEM_FIELDS if field not in sub]
        if missing:
            errors.append(f"subsystem[{index}] missing fields {missing}")
        sid = sub.get("id")
        if not isinstance(sid, str) or not sid:
            errors.append(f"subsystem[{index}] missing id")
        elif sid in seen_subsystems:
            errors.append(f"duplicate subsystem {sid}")
        else:
            seen_subsystems.add(sid)
    if len(seen_subsystems) < 20:
        errors.append(f"subsystem coverage too small: {len(seen_subsystems)}")
    for key in ("production_release_blockers", "active_experiment_restrictions", "reconciliation"):
        if key not in data:
            errors.append(f"missing top-level {key}")
    open_items = [
        item.get("id") for item in items
        if isinstance(item, dict) and item.get("status") not in {
            "RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED", "NOT_APPLICABLE_VERIFIED"
        }
    ]
    blockers = data.get("production_release_blockers", [])
    for blocker in blockers:
        if blocker not in ids:
            errors.append(f"unknown release blocker {blocker}")
    if data.get("reconciliation", {}).get("completion_claimed") and open_items:
        errors.append(f"completion claimed with open items {open_items}")
    for index, restriction in enumerate(data.get("active_experiment_restrictions", [])):
        if not isinstance(restriction, dict):
            errors.append(f"restriction[{index}] not object")
            continue
        for field in ("restriction", "why", "removal_condition"):
            if not restriction.get(field):
                errors.append(f"restriction[{index}] missing {field}")
    result = {
        "ok": not errors,
        "errors": errors,
        "items": len(items),
        "open_items": open_items,
        "subsystems": len(seen_subsystems),
        "release_blockers": data.get("production_release_blockers", []),
        "completion_claimed": data.get("reconciliation", {}).get("completion_claimed", False),
    }
    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
