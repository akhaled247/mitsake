#!/usr/bin/env python3
"""Deterministic helpers for humanities-informed research reasoning.

Supports three lightweight structures without LLM calls:
- `check-case`: validate a case/precedent analysis (facts, source, material
  differences, competing explanations, transfer hypothesis, falsification).
- `check-argument`: validate an argument reconstruction (premises, implicit
  premises, evidence, alternatives, assumptions, scope, qualifier, rebuttal).
- `ach`: compute an Analysis of Competing Hypotheses matrix from consistency
  ratings (Heuer 1999), listing diagnostic evidence and inconsistency scores.

These validate reasoning structure and bookkeeping only; they do not establish
truth, automate judgment, or replace empirical tests.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

EVIDENCE_STATUSES = {
    "established", "empirical", "replicated", "theory", "interpretive",
    "anecdote", "speculative", "proposed_adaptation",
}
SOURCE_TYPES = {"primary", "secondary", "analysis", "anecdote", "review", "book", "theory"}
CONCLUSION_STRENGTHS = {"established", "supported", "provisional", "speculative"}
ACH_RATINGS = {"consistent", "neutral", "inconsistent", "unknown"}


def nonempty_text(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def nonempty_str_list(v: Any, min_n: int = 1) -> bool:
    return isinstance(v, list) and len(v) >= min_n and all(nonempty_text(x) for x in v)


def load_json(path: str) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8-sig")
    obj = json.loads(text)
    if not isinstance(obj, dict):
        raise ValueError("root must be a JSON object")
    return obj


def check_case(obj: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    for key in ("case_id", "observable_facts", "evidence_status", "decision_or_behavior",
                "consequence", "similarities", "material_differences", "analogy_limits",
                "competing_explanations", "transfer_hypothesis", "confidence_limits"):
        if key not in obj:
            errors.append(f"missing {key}")
    for key in ("case_id", "decision_or_behavior", "consequence", "transfer_hypothesis", "confidence_limits"):
        if not nonempty_text(obj.get(key)):
            errors.append(f"{key} must be non-empty text")
    if obj.get("evidence_status") not in EVIDENCE_STATUSES:
        errors.append(f"evidence_status must be one of {sorted(EVIDENCE_STATUSES)}")
    src = obj.get("source")
    if not isinstance(src, dict):
        errors.append("source must be an object with citation/identifier/source_type")
    else:
        if not nonempty_text(src.get("citation")):
            errors.append("source.citation required")
        if not nonempty_text(src.get("identifier")):
            errors.append("source.identifier required (DOI/URL/ISBN/archive id)")
        if src.get("source_type") not in SOURCE_TYPES:
            errors.append(f"source.source_type must be one of {sorted(SOURCE_TYPES)}")
        if src.get("source_type") == "anecdote" and obj.get("evidence_status") in ("established", "replicated"):
            errors.append("an anecdotal source cannot be labeled established/replicated evidence")
    for key, min_n in (("observable_facts", 1), ("similarities", 1), ("material_differences", 1),
                       ("analogy_limits", 1), ("competing_explanations", 2)):
        if not nonempty_str_list(obj.get(key), min_n):
            errors.append(f"{key} must contain at least {min_n} non-empty string(s)")
    if isinstance(obj.get("competing_explanations"), list) and len(obj["competing_explanations"]) < 2:
        errors.append("competing_explanations needs at least two alternatives")
    # Observable facts should not smuggle inferred mental states as facts.
    mental_words = ("he thought", "she thought", "his brain", "her brain", "he felt", "she felt",
                    "he believed", "she believed", "intended to signal")
    facts_text = " ".join(str(x) for x in (obj.get("observable_facts") or [])).lower()
    if any(w in facts_text for w in mental_words):
        warnings.append("observable_facts seems to include inferred/private mental states; move to an interpretation with a competing explanation")
    fx = obj.get("falsification_test")
    if not isinstance(fx, dict):
        errors.append("falsification_test object required")
    else:
        for k in ("change", "metric", "criterion", "budget"):
            if not nonempty_text(fx.get(k)):
                errors.append(f"falsification_test.{k} required")
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def check_argument(obj: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = [], []
    for key in ("claim", "premises", "implicit_premises", "evidence", "alternative_explanations",
                "assumptions", "scope_limitations", "qualifier", "rebuttal_conditions",
                "conclusion_strength"):
        if key not in obj:
            errors.append(f"missing {key}")
    for key in ("claim", "qualifier"):
        if not nonempty_text(obj.get(key)):
            errors.append(f"{key} must be non-empty text")
    if not nonempty_str_list(obj.get("premises"), 1):
        errors.append("premises needs at least one non-empty string")
    if not isinstance(obj.get("implicit_premises"), list) or not all(nonempty_text(x) for x in obj["implicit_premises"]):
        errors.append("implicit_premises must be a list of strings (may be empty only if genuinely none)")
    if not isinstance(obj.get("evidence"), list) or not obj["evidence"]:
        errors.append("evidence must be a non-empty list")
    else:
        for i, e in enumerate(obj["evidence"]):
            if not isinstance(e, dict) or not nonempty_text(e.get("claim")) or not nonempty_text(e.get("source")):
                errors.append(f"evidence[{i}] needs non-empty claim and source")
    for key, min_n in (("alternative_explanations", 2), ("assumptions", 1), ("scope_limitations", 1),
                       ("rebuttal_conditions", 1)):
        if not nonempty_str_list(obj.get(key), min_n):
            errors.append(f"{key} needs at least {min_n} non-empty string(s)")
    strength = obj.get("conclusion_strength")
    if strength not in CONCLUSION_STRENGTHS:
        errors.append(f"conclusion_strength must be one of {sorted(CONCLUSION_STRENGTHS)}")
    if strength == "established":
        evs = obj.get("evidence") or []
        if not any(isinstance(e, dict) and str(e.get("status", "")).lower() in
                   ("replicated", "meta_analysis", "independent_replication", "established") for e in evs):
            errors.append("established conclusion_strength requires an explicit replicated/meta-analytic evidence status")
        if not obj.get("scope_limitations"):
            errors.append("established conclusion needs scope limitations")
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def ach_summary(obj: dict[str, Any]) -> dict[str, Any]:
    hyps_raw = obj.get("hypotheses")
    evidence_raw = obj.get("evidence")
    if not isinstance(hyps_raw, list) or len(hyps_raw) < 2:
        raise ValueError("ACH requires at least two hypotheses")
    if not isinstance(evidence_raw, list) or not evidence_raw:
        raise ValueError("ACH requires at least one evidence item")
    hyps: list[str] = []
    for i, h in enumerate(hyps_raw):
        if isinstance(h, str) and h.strip():
            hid = h.strip()
        elif isinstance(h, dict) and nonempty_text(h.get("id")):
            hid = h["id"].strip()
        else:
            raise ValueError(f"hypotheses[{i}] requires id/string")
        if hid in hyps:
            raise ValueError(f"duplicate hypothesis id {hid!r}")
        hyps.append(hid)
    scores = {h: {"inconsistent": 0, "consistent": 0, "neutral": 0, "unknown": 0,
                  "weighted_inconsistency": 0.0} for h in hyps}
    diagnostic = []
    non_diagnostic = []
    matrix = []
    seen_ev = set()
    for i, e in enumerate(evidence_raw):
        if not isinstance(e, dict):
            raise ValueError(f"evidence[{i}] must be object")
        eid = str(e.get("id", f"E{i+1}"))
        if eid in seen_ev:
            raise ValueError(f"duplicate evidence id {eid!r}")
        seen_ev.add(eid)
        ratings_raw = e.get("ratings")
        if not isinstance(ratings_raw, dict):
            raise ValueError(f"evidence {eid}: ratings object required")
        if set(ratings_raw) != set(hyps):
            missing = sorted(set(hyps) - set(ratings_raw))
            extra = sorted(set(ratings_raw) - set(hyps))
            raise ValueError(f"evidence {eid}: ratings keys mismatch (missing={missing}, extra={extra})")
        weight = e.get("weight", 1)
        if isinstance(weight, bool) or not isinstance(weight, (int, float)) or weight < 0:
            raise ValueError(f"evidence {eid}: weight must be a non-negative number")
        row = {"id": eid, "description": str(e.get("description", ""))[:200],
               "source": str(e.get("source", ""))[:200], "weight": weight, "ratings": {}}
        unique = set()
        for h in hyps:
            r = str(ratings_raw[h]).strip().lower()
            if r not in ACH_RATINGS:
                raise ValueError(f"evidence {eid}: rating for {h} must be one of {sorted(ACH_RATINGS)}")
            row["ratings"][h] = r
            scores[h][r] += 1
            if r == "inconsistent":
                scores[h]["weighted_inconsistency"] += float(weight)
            if r != "unknown":
                unique.add((r, float(weight)))
        matrix.append(row)
        # diagnostic if non-unknown ratings differ across hypotheses (actual direction/weight)
        dirs = {(r, float(weight)) for h in hyps for r in [row["ratings"][h]] if r != "unknown"}
        if len(dirs) > 1:
            diagnostic.append(eid)
        else:
            non_diagnostic.append(eid)
    ranked = sorted(hyps, key=lambda h: (
        scores[h]["weighted_inconsistency"], scores[h]["inconsistent"],
        -scores[h]["consistent"], hyps.index(h)))
    return {
        "schema": "mitsake-ach-v1",
        "hypotheses": hyps,
        "evidence_count": len(evidence_raw),
        "scores": scores,
        "ranked_by_fewest_inconsistencies": ranked,
        "diagnostic_evidence": diagnostic,
        "non_diagnostic_evidence": non_diagnostic,
        "matrix": matrix,
        "caveat": "ACH ranks consistency with listed evidence only; it is not a probability, proof, or substitute for independently verifying evidence. Inspect disconfirming evidence and competing explanations before deciding.",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check-case"); p.add_argument("--file", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("check-argument"); p.add_argument("--file", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("ach"); p.add_argument("--file", required=True); p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        obj = load_json(args.file)
        if args.cmd == "check-case":
            out = check_case(obj)
            if args.json:
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                print(f"ok={out['ok']} errors={len(out['errors'])} warnings={len(out['warnings'])}")
                for e in out["errors"]:
                    print("ERROR:", e)
                for w in out["warnings"]:
                    print("WARNING:", w)
            return 0 if out["ok"] else 1
        if args.cmd == "check-argument":
            out = check_argument(obj)
            if args.json:
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                print(f"ok={out['ok']} errors={len(out['errors'])} warnings={len(out['warnings'])}")
                for e in out["errors"]:
                    print("ERROR:", e)
                for w in out["warnings"]:
                    print("WARNING:", w)
            return 0 if out["ok"] else 1
        if args.cmd == "ach":
            out = ach_summary(obj)
            if args.json:
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                print("ACH ranked by fewest weighted inconsistencies:")
                for h in out["ranked_by_fewest_inconsistencies"]:
                    s = out["scores"][h]
                    print(f"  {h}: weighted_inconsistent={s['weighted_inconsistency']} "
                          f"inconsistent={s['inconsistent']} consistent={s['consistent']} unknown={s['unknown']}")
                print("diagnostic_evidence: " + ", ".join(out["diagnostic_evidence"]))
                print("caveat: " + out["caveat"])
            return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
