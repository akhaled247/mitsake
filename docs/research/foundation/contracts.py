#!/usr/bin/env python3
"""Explicit semantic contracts and evidence levels for Mitsake research artifacts.

Stdlib-only deterministic validation; no inference calls. These contracts do not
prove a claim; they prevent incompatible quantities and unsupported evidence
strength from being silently combined or promoted.

CLI examples:
  python docs/research/foundation/contracts.py list
  python docs/research/foundation/contracts.py compat raw_action_score terminal_score_settlement
  python docs/research/foundation/contracts.py check-evidence --file evidence.json
  python docs/research/foundation/contracts.py export-json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCHEMA_VERSION = "mitsake-semantic-contracts/v1"

# Ordered evidence ladder: stronger levels inherit no automatic inference from
# weaker ones. A proxy improvement cannot become a strength claim by repetition.
EVIDENCE_LEVELS = [
    {"id": "mathematical_conjecture", "rank": 1,
     "definition": "Unproven mathematical/research conjecture or proposed formulation.",
     "may_support": ["hypothesis_generation", "cheap_test_design"]},
    {"id": "verified_mathematical_property", "rank": 2,
     "definition": "Property checked by derivation or exact symbolic/brute-force oracle within stated assumptions.",
     "may_support": ["bounded_planning", "implementation_constraint"]},
    {"id": "correctness_fixture", "rank": 3,
     "definition": "Focused correctness test/fixture passed on the stated implementation and revision.",
     "may_support": ["implementation_correctness_within_scope"]},
    {"id": "mechanism_demonstration", "rank": 4,
     "definition": "Diagnostic/outcome-blind probe demonstrates the proposed mechanism acts as described; not strength.",
     "may_support": ["mechanism_hypothesis", "integration_screen_design"]},
    {"id": "development_diagnostic", "rank": 5,
     "definition": "Exploratory diagnostic or postmortem on development data; may be outcome-conditioned; not strength.",
     "may_support": ["hypothesis_generation", "cheap_falsification"]},
    {"id": "proxy_improvement", "rank": 6,
     "definition": "Improvement on an unvalidated/exploratory proxy metric or small local root cohort.",
     "may_support": ["screen_candidate", "further_testing"]},
    {"id": "held_out_proxy_improvement", "rank": 7,
     "definition": "Improvement on an independent/held-out proxy or offline dataset; still not competitive strength.",
     "may_support": ["confirmatory_screen_candidate", "registered_panel_justification"]},
    {"id": "production_integration_evidence", "rank": 8,
     "definition": "Correctness/clock/isolation/integration evidence for a production path under registered gates.",
     "may_support": ["integration_readiness", "promotion_panel_candidate"]},
    {"id": "external_competitive_evidence", "rank": 9,
     "definition": "Matched-rule/clock external competitive panel evidence on a registered fresh cohort with uncertainty.",
     "may_support": ["competitive_strength_claim_within_cohort_and_config"]},
    {"id": "independently_replicated_competitive_improvement", "rank": 10,
     "definition": "Fresh independent replication of competitive improvement with uncertainty and integrity audits.",
     "may_support": ["champion_adoption_consideration", "replicated_strength_claim"]},
]
LEVEL_BY_ID = {x["id"]: x for x in EVIDENCE_LEVELS}
LEVEL_BY_RANK = {x["rank"]: x["id"] for x in EVIDENCE_LEVELS}

# Machine-checkable quantity contracts. `incompatible_with` is symmetric and
# deliberately includes quantities that are frequently confused in this repo.
QUANTITY_CONTRACTS = {
    "raw_action_score": {
        "category": "scoring", "unit": "points", "perspective": "acting_player_or_move",
        "horizon": "immediate_placement", "bound_status": "exact_arithmetic",
        "definition": "Immediate score of placements including blanks/premiums/cross-words; excludes endgame rack settlement.",
        "incompatible_with": ["terminal_score_settlement"],
    },
    "terminal_score_settlement": {
        "category": "scoring", "unit": "points", "perspective": "final_player_scores",
        "horizon": "game_terminal", "bound_status": "exact_arithmetic",
        "definition": "Final scores including playout/rack bonuses or penalties and six-zero/endgame adjustments.",
        "incompatible_with": ["raw_action_score"],
    },
    "score_spread": {
        "category": "outcome", "unit": "points_difference", "perspective": "candidate_minus_control_or_search_minus_opponent",
        "horizon": "game_terminal", "bound_status": "exact_arithmetic_given_terminal_scores",
        "definition": "Terminal score difference with explicitly declared sign perspective.",
        "incompatible_with": ["match_point_expectation", "win_probability", "raw_action_score"],
    },
    "match_point_expectation": {
        "category": "outcome", "unit": "match_points_in_0_0_5_1", "perspective": "candidate_or_search",
        "horizon": "game_terminal", "bound_status": "exact_from_WDL",
        "definition": "Win=1, draw=0.5, loss=0 average / expectation; distinct from points spread.",
        "incompatible_with": ["score_spread", "raw_action_score", "win_probability"],
    },
    "win_probability": {
        "category": "outcome", "unit": "probability_0_1", "perspective": "declared_player",
        "horizon": "declared_future_or_terminal", "bound_status": "estimate_unless_oracle_exact",
        "definition": "Probability of winning under an explicit model/opponent/state; distinct from realized WDL and spread.",
        "incompatible_with": ["score_spread", "match_point_expectation", "raw_action_score"],
    },
    "retained_rack_value": {
        "category": "evaluation", "unit": "equity_or_points_estimate", "perspective": "acting_player_after_play_before_draw",
        "horizon": "between_turn_before_replenishment", "bound_status": "estimate_unless_exact_small_case",
        "definition": "Value of the rack retained immediately after a play, before drawing replacement tiles.",
        "incompatible_with": ["replenished_rack_value", "raw_action_score"],
    },
    "replenished_rack_value": {
        "category": "evaluation", "unit": "equity_or_points_estimate", "perspective": "acting_player_after_draw",
        "horizon": "next_turn_deal_after_draw", "bound_status": "estimate_or_expectation",
        "definition": "Value of the next-turn rack after drawing replacement tiles (expectation over legal draws if uncertain).",
        "incompatible_with": ["retained_rack_value"],
    },
    "exact_value": {
        "category": "search_semantics", "unit": "declared_value_units", "perspective": "declared_root_player",
        "horizon": "explicit_solver_game_model", "bound_status": "exact",
        "definition": "Provably exact value under the declared complete legal game model; incomplete/interrupted search is not exact.",
        "incompatible_with": ["lower_bound", "upper_bound", "estimate", "interrupted_result"],
    },
    "lower_bound": {
        "category": "search_semantics", "unit": "declared_value_units", "perspective": "declared_root_player",
        "horizon": "explicit_solver_game_model", "bound_status": "lower_bound",
        "definition": "Valid lower bound (or proven fail-low bound), not an exact value.",
        "incompatible_with": ["exact_value", "upper_bound", "estimate"],
    },
    "upper_bound": {
        "category": "search_semantics", "unit": "declared_value_units", "perspective": "declared_root_player",
        "horizon": "explicit_solver_game_model", "bound_status": "upper_bound",
        "definition": "Valid upper bound (or proven fail-high bound), not an exact value.",
        "incompatible_with": ["exact_value", "lower_bound", "estimate"],
    },
    "estimate": {
        "category": "search_semantics", "unit": "declared_value_units", "perspective": "declared_estimator",
        "horizon": "declared_sample_or_model", "bound_status": "estimate",
        "definition": "Sampled/approximate estimate with uncertainty; never silently treated as exact/bound.",
        "incompatible_with": ["exact_value", "lower_bound", "upper_bound"],
    },
    "completed_search": {
        "category": "search_completion", "unit": "result_plus_status", "perspective": "search_call",
        "horizon": "single_decision_or_solve", "bound_status": "complete",
        "definition": "Search finished all declared work/termination condition without interruption/timeout/fallback truncation.",
        "incompatible_with": ["interrupted_result", "partial_result"],
    },
    "interrupted_result": {
        "category": "search_completion", "unit": "result_plus_status", "perspective": "search_call",
        "horizon": "single_decision_or_solve", "bound_status": "incomplete",
        "definition": "Deadline/timeout/cancel/fallback stopped search; result must not be labeled completed or exact proof.",
        "incompatible_with": ["completed_search", "exact_value"],
    },
    "partial_result": {
        "category": "search_completion", "unit": "result_plus_status", "perspective": "search_call",
        "horizon": "single_decision_or_solve", "bound_status": "incomplete",
        "definition": "Only a subset of declared actions/nodes evaluated; not complete proof/value.",
        "incompatible_with": ["completed_search", "exact_value"],
    },
    "genuine_zero": {
        "category": "value_presence", "unit": "same_as_quantity", "perspective": "asset_or_evaluation",
        "horizon": "lookup", "bound_status": "present_measured_zero",
        "definition": "A measured/defined zero value (e.g. observed score/equity zero).",
        "incompatible_with": ["missing_asset", "unsupported_key"],
    },
    "missing_asset": {
        "category": "value_presence", "unit": "none", "perspective": "asset_lookup",
        "horizon": "lookup", "bound_status": "absent",
        "definition": "Required asset/table/entry absent; must propagate as missing/error/fallback, never silently 0.",
        "incompatible_with": ["genuine_zero", "unsupported_key"],
    },
    "unsupported_key": {
        "category": "value_presence", "unit": "none", "perspective": "asset_lookup",
        "horizon": "lookup", "bound_status": "unsupported",
        "definition": "Key/rack-size/table entry not supported by the asset; distinct from a genuine zero.",
        "incompatible_with": ["genuine_zero", "missing_asset"],
    },
    "public_information": {
        "category": "information_boundary", "unit": "public_state", "perspective": "acting_player",
        "horizon": "current_public_history", "bound_status": "available",
        "definition": "Information derivable from board, own rack, scores, history, and legal remaining-tile multiset.",
        "incompatible_with": ["privileged_diagnostic"],
    },
    "privileged_diagnostic": {
        "category": "information_boundary", "unit": "oracle_or_hidden_state", "perspective": "offline_audit_only",
        "horizon": "audit_posthoc", "bound_status": "not_allowed_in_decision_path",
        "definition": "Hidden rack/bag/order or outcome-conditioned diagnostic data; allowed only in audits, never production decision input.",
        "incompatible_with": ["public_information"],
    },
    "requested_budget_ms": {
        "category": "clock_budget", "unit": "milliseconds", "perspective": "configured_contract",
        "horizon": "decision_deadline", "bound_status": "requested",
        "definition": "Configured requested decision budget (e.g. actor clock allocation).",
        "incompatible_with": ["actual_charged_ms", "external_elapsed_ms", "internal_search_time_ms"],
    },
    "internal_search_time_ms": {
        "category": "clock_budget", "unit": "milliseconds", "perspective": "engine_internal_search",
        "horizon": "decision", "bound_status": "measured",
        "definition": "Measured internal search computation time; excludes external process/IPC/wrapper overhead unless declared.",
        "incompatible_with": ["requested_budget_ms", "external_elapsed_ms"],
    },
    "external_elapsed_ms": {
        "category": "clock_budget", "unit": "milliseconds", "perspective": "external_harness_clock",
        "horizon": "decision", "bound_status": "measured",
        "definition": "Measured external wall-clock elapsed time for a decision/IPC call, including overhead.",
        "incompatible_with": ["requested_budget_ms", "internal_search_time_ms"],
    },
    "actual_charged_ms": {
        "category": "clock_budget", "unit": "milliseconds", "perspective": "charged_clock_or_budget_account",
        "horizon": "decision", "bound_status": "measured",
        "definition": "Actual resource/time charged under the declared clock contract; distinct from requested budget.",
        "incompatible_with": ["requested_budget_ms"],
    },
    "development_proxy": {
        "category": "claim_strength", "unit": "proxy_metric", "perspective": "development_cohort",
        "horizon": "offline_or_development", "bound_status": "not_competitive_strength",
        "definition": "Proxy/metric improvement on development data; cannot be reported as competitive playing strength.",
        "incompatible_with": ["competitive_strength_evidence"],
    },
    "competitive_strength_evidence": {
        "category": "claim_strength", "unit": "matched_panel_outcome", "perspective": "external_opponent_panel",
        "horizon": "registered_fresh_cohort", "bound_status": "evidence_grade_required",
        "definition": "External matched-rule/clock competitive evidence with uncertainty and independent audits.",
        "incompatible_with": ["development_proxy"],
    },
}
QUANTITY_BY_CATEGORY = {}
for _qid, _c in QUANTITY_CONTRACTS.items():
    QUANTITY_BY_CATEGORY.setdefault(_c["category"], []).append(_qid)


def quantity_contract(qid: str) -> dict:
    if qid not in QUANTITY_CONTRACTS:
        raise KeyError(f"unknown semantic quantity: {qid}")
    return dict(QUANTITY_CONTRACTS[qid])


def check_quantity_compat(a: str, b: str, operation: str = "compare") -> dict:
    """Check whether two semantic quantities may be combined/compared."""
    errors = []
    if a not in QUANTITY_CONTRACTS:
        errors.append(f"unknown quantity {a!r}")
    if b not in QUANTITY_CONTRACTS:
        errors.append(f"unknown quantity {b!r}")
    if errors:
        return {"ok": False, "a": a, "b": b, "operation": operation, "errors": errors}
    if a == b:
        return {"ok": True, "a": a, "b": b, "operation": operation, "errors": []}
    a_in = set(QUANTITY_CONTRACTS[a].get("incompatible_with", []))
    b_in = set(QUANTITY_CONTRACTS[b].get("incompatible_with", []))
    if b in a_in or a in b_in:
        errors.append(f"{a} and {b} are semantically incompatible for {operation}; convert explicitly with provenance")
        return {"ok": False, "a": a, "b": b, "operation": operation, "errors": errors}
    # Different categories/perspectives are not automatically compatible:
    # allow only clearly aligned same-category quantities or explicit compatible
    # declarations. Fail closed on unlisted cross-category comparisons.
    ca, cb = QUANTITY_CONTRACTS[a]["category"], QUANTITY_CONTRACTS[b]["category"]
    if ca != cb:
        errors.append(f"cross-category comparison requires explicit conversion/contract: {a} ({ca}) vs {b} ({cb})")
    return {"ok": not errors, "a": a, "b": b, "operation": operation, "errors": errors}


def check_quantity_value(record: dict) -> dict:
    """Validate a structured metric record with explicit quantity metadata."""
    errors = []
    if not isinstance(record, dict):
        return {"ok": False, "errors": ["record must be object"]}
    qid = record.get("quantity")
    if qid not in QUANTITY_CONTRACTS:
        errors.append(f"unknown/missing quantity: {qid!r}")
    else:
        c = QUANTITY_CONTRACTS[qid]
        if "value" not in record:
            errors.append("missing value")
        elif record.get("missing") is True and record.get("value") not in (None, "missing"):
            errors.append("missing flag with non-missing value")
        if record.get("unit") and c.get("unit") and record["unit"] != c["unit"]:
            errors.append(f"unit {record['unit']!r} does not match contract {c['unit']!r}")
        if record.get("perspective") and record.get("perspective") != c["perspective"]:
            # perspective may include declared suffix; require explicit match prefix or metadata
            if c["perspective"] not in str(record["perspective"]):
                errors.append(f"perspective {record['perspective']!r} does not declare contract perspective {c['perspective']!r}")
    if record.get("missing") is True and qid in ("genuine_zero",):
        errors.append("genuine_zero cannot be marked missing")
    if record.get("value") == 0 and qid in ("missing_asset", "unsupported_key"):
        errors.append("missing/unsupported asset must not carry numeric 0 as if genuine zero")
    return {"ok": not errors, "errors": errors}


def validate_evidence_record(record: dict) -> dict:
    """Validate an evidence claim's level, scope, limitations, and promotion use."""
    errors, warnings = [], []
    if not isinstance(record, dict):
        return {"ok": False, "errors": ["evidence record must be object"], "warnings": []}
    level = record.get("level")
    if level not in LEVEL_BY_ID:
        errors.append(f"level must be one of {list(LEVEL_BY_ID)}")
        rank = 0
    else:
        rank = LEVEL_BY_ID[level]["rank"]
    for key in ("claim", "scope", "source"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            errors.append(f"{key} is required")
    limits = record.get("limitations")
    if not isinstance(limits, list) or not limits or not all(isinstance(x, str) and x.strip() for x in limits):
        errors.append("limitations must be a non-empty list of strings")
    claim_use = record.get("claim_use", "descriptive")
    allowed_strength_uses = {
        "competitive_strength_claim": 9,
        "champion_adoption": 10,
        "independently_replicated_claim": 10,
    }
    if claim_use in allowed_strength_uses and rank < allowed_strength_uses[claim_use]:
        errors.append(f"claim_use {claim_use!r} requires evidence rank >= {allowed_strength_uses[claim_use]} (got {level!r})")
    if record.get("proxy_improvement") and claim_use in allowed_strength_uses:
        errors.append("proxy improvement cannot be promoted to a competitive strength/champion claim")
    if record.get("outcome") in ("failed", "closed_failed", "integrity_stop") and claim_use in ("universal_mechanism_refutation",):
        if not record.get("reopen_conditions"):
            errors.append("failed experiment cannot claim universal mechanism refutation without scope/reopen conditions")
    if level in ("development_diagnostic", "proxy_improvement", "held_out_proxy_improvement", "mechanism_demonstration"):
        if claim_use in ("champion_adoption", "competitive_strength_claim"):
            errors.append("non-external evidence cannot justify strength/adoption claim")
    if not record.get("artifact"):
        warnings.append("no artifact path recorded; provenance weak")
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def validate_provenance_contamination(record: dict, *, rank: int = 0, claim_use: str = "descriptive") -> dict:
    """Validate provenance/contamination metadata and fail closed on contaminated evidence.

    Expected shape:
      source_revision, identity (or identity_fingerprint), artifacts {relative_path: sha256},
      data_splits {exploratory|validation|heldout: [item_ids]},
      contamination {outcome_conditioned, heldout_touched_during_development,
                     hidden_information_used_in_decision} booleans.
    """
    errors, warnings = [], []
    if not isinstance(record, dict):
        return {"ok": False, "errors": ["provenance must be object"], "warnings": []}
    if not isinstance(record.get("source_revision"), str) or not record["source_revision"].strip():
        errors.append("provenance.source_revision is required")
    ident = record.get("identity") or record.get("identity_fingerprint")
    if not isinstance(ident, str) or not ident.strip():
        errors.append("provenance.identity or identity_fingerprint is required")
    arts = record.get("artifacts")
    if not isinstance(arts, dict) or not arts:
        errors.append("provenance.artifacts must be a non-empty path -> sha256 mapping")
    else:
        for path, sha in arts.items():
            if not isinstance(path, str) or not path.strip():
                errors.append("artifact path must be non-empty string")
                continue
            if path.startswith(("/", "\\")) or ":" in path or ".." in path.replace("\\", "/").split("/"):
                errors.append(f"artifact path must be repo-relative without traversal: {path!r}")
            if not isinstance(sha, str) or len(sha) != 64 or any(c not in "0123456789abcdefABCDEF" for c in sha):
                errors.append(f"artifact sha256 invalid for {path}")
    splits = record.get("data_splits")
    if not isinstance(splits, dict) or not splits:
        errors.append("provenance.data_splits must be a non-empty split mapping")
    else:
        seen: dict[str, str] = {}
        for name, entries in splits.items():
            if not isinstance(entries, list) or any(not isinstance(x, str) or not x.strip() for x in entries):
                errors.append(f"data_splits.{name} must be a list of non-empty strings")
                continue
            for x in entries:
                if x in seen:
                    errors.append(f"data item {x!r} appears in multiple splits: {seen[x]} and {name}")
                else:
                    seen[x] = str(name)
        if rank >= 7:
            for name in ("exploratory", "validation", "heldout"):
                if not isinstance(splits.get(name), list) or not splits.get(name):
                    errors.append(f"data_splits.{name} must be non-empty for held-out/external evidence")
        else:
            for name in ("exploratory", "validation", "heldout"):
                if name not in splits:
                    warnings.append(f"data_splits.{name} not declared")
    cont = record.get("contamination")
    if not isinstance(cont, dict):
        errors.append("provenance.contamination object is required")
    else:
        for key in ("outcome_conditioned", "heldout_touched_during_development", "hidden_information_used_in_decision"):
            if not isinstance(cont.get(key), bool):
                errors.append(f"contamination.{key} must be boolean")
        if cont.get("heldout_touched_during_development") is True:
            errors.append("contaminated heldout split: development access recorded")
        if cont.get("outcome_conditioned") is True:
            if rank >= 7 or claim_use in ("competitive_strength_claim", "champion_adoption",
                                          "independently_replicated_claim", "confirmatory", "heldout_confirmation"):
                errors.append("outcome-conditioned analysis cannot support held-out/confirmatory/strength evidence")
            else:
                warnings.append("outcome-conditioned provenance declared; diagnostic use only")
        if cont.get("hidden_information_used_in_decision") is True:
            if rank >= 6 or claim_use not in ("descriptive", "diagnostic"):
                errors.append("hidden-information use in a decision path is privileged diagnostic data, not production evidence")
            else:
                warnings.append("hidden-information use declared; audit/diagnostic only")
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def contracts_export() -> dict:
    return {
        "schema": SCHEMA_VERSION,
        "evidence_levels": EVIDENCE_LEVELS,
        "quantities": QUANTITY_CONTRACTS,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("compat"); p.add_argument("a"); p.add_argument("b"); p.add_argument("--operation", default="compare"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("check-evidence"); p.add_argument("--file", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("check-value"); p.add_argument("--file", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("check-provenance"); p.add_argument("--file", required=True); p.add_argument("--rank", type=int, default=0)
    p.add_argument("--claim-use", default="descriptive"); p.add_argument("--json", action="store_true")
    sub.add_parser("export-json")
    args = ap.parse_args(argv)
    if args.cmd == "list":
        for lvl in EVIDENCE_LEVELS:
            print(f"{lvl['rank']:2d} {lvl['id']}: {lvl['definition']}")
        print("\nQuantities:")
        for qid, c in sorted(QUANTITY_CONTRACTS.items()):
            print(f"- {qid} [{c['category']}] ({c['unit']}): {c['definition']}")
        return 0
    if args.cmd == "compat":
        out = check_quantity_compat(args.a, args.b, args.operation)
        print(json.dumps(out, indent=2) if args.json else ("OK" if out["ok"] else "INCOMPATIBLE: " + "; ".join(out["errors"])))
        return 0 if out["ok"] else 1
    if args.cmd == "export-json":
        print(json.dumps(contracts_export(), indent=2))
        return 0
    try:
        obj = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
    except Exception as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}), file=sys.stderr)
        return 2
    if args.cmd == "check-evidence":
        out = validate_evidence_record(obj)
    elif args.cmd == "check-value":
        out = check_quantity_value(obj)
    else:
        out = validate_provenance_contamination(obj, rank=args.rank, claim_use=args.claim_use)
    print(json.dumps(out, indent=2) if args.json else (f"ok={out['ok']} errors={out.get('errors', [])}"))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
