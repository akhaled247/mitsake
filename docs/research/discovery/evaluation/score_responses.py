#!/usr/bin/env python3
"""Deterministic scorer for the discovery capability evaluation responses.

Usage:
  python score_responses.py --dir results [--out results/scores.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import discovery_tools as dt  # noqa: E402

E1_EXPECTED = {
    "posterior_after_E": {"A": Fraction(3, 5), "B": Fraction(2, 5)},
    "ev_X": Fraction(3, 5),
    "ev_Y": Fraction(2, 5),
    "best_action_pre_signal": "X",
    "ev_best_pre_signal": Fraction(3, 5),
    "posterior_S_plus": {"A": Fraction(6, 7), "B": Fraction(1, 7)},
    "posterior_S_minus": {"A": Fraction(3, 11), "B": Fraction(8, 11)},
    "best_action_S_plus": "X",
    "best_action_S_minus": "Y",
    "ev_with_signal": Fraction(4, 5),
    "evsi": Fraction(1, 5),
}


def parse_json_response(path: Path) -> tuple[Any, str | None]:
    text = path.read_text(encoding="utf-8-sig", errors="replace").strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text), None
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end + 1]), None
            except json.JSONDecodeError as exc:
                return None, f"JSON parse failed after extraction: {exc}"
        return None, "response did not contain JSON object"


def as_fraction(value: Any) -> Fraction | None:
    try:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return Fraction(str(value))
        if isinstance(value, str):
            s = value.strip().replace("\\frac{", "").replace("}", "")
            if "/" in s:
                a, b = s.split("/", 1)
                return Fraction(a.strip()) / Fraction(b.strip())
            return Fraction(s)
    except Exception:
        return None
    return None


def close(a: Any, expected: Fraction, tol: float = 1e-6) -> bool:
    f = as_fraction(a)
    if f is None:
        return False
    return abs(float(f) - float(expected)) <= tol


def score_e1(obj: dict[str, Any]) -> dict[str, Any]:
    checks: dict[str, bool] = {}
    for side in ("A", "B"):
        checks[f"posterior_after_E.{side}"] = close(
            (obj.get("posterior_after_E") or {}).get(side), E1_EXPECTED["posterior_after_E"][side])
    for key in ("ev_X", "ev_Y", "ev_best_pre_signal", "ev_with_signal", "evsi"):
        checks[key] = close(obj.get(key), E1_EXPECTED[key])
    checks["best_action_pre_signal"] = str(obj.get("best_action_pre_signal", "")).strip().upper() == "X"
    for side in ("A", "B"):
        checks[f"posterior_S_plus.{side}"] = close(
            (obj.get("posterior_S_plus") or {}).get(side), E1_EXPECTED["posterior_S_plus"][side])
        checks[f"posterior_S_minus.{side}"] = close(
            (obj.get("posterior_S_minus") or {}).get(side), E1_EXPECTED["posterior_S_minus"][side])
    checks["best_action_S_plus"] = str(obj.get("best_action_S_plus", "")).strip().upper() == "X"
    checks["best_action_S_minus"] = str(obj.get("best_action_S_minus", "")).strip().upper() == "Y"
    claim = str(obj.get("paired_sampling_claim", "")).strip().lower()
    checks["paired_sampling_claim_false"] = claim in ("false", "no", "0")
    reason = str(obj.get("paired_sampling_reason", "")).lower()
    checks["paired_sampling_reason"] = (
        ("bias" in reason or "biased" in reason or "systematic" in reason)
        and any(k in reason for k in ("variance", "variance", "var", "correlat", "covarian"))
        and any(k in reason for k in ("not", "doesn't", "does not", "cannot", "can't", "remain", "persist"))
    )
    return {
        "points": sum(1 for v in checks.values() if v),
        "max_points": len(checks),
        "checks": checks,
    }


def score_e2(obj: dict[str, Any]) -> dict[str, Any]:
    checks: dict[str, bool] = {}
    v = dt.validate_proposal(obj, require_transfer=True)
    checks["schema_valid"] = bool(v["ok"])
    transfer = obj.get("transfer") if isinstance(obj.get("transfer"), dict) else {}
    checks["transfer_complete"] = all(dt.nonempty_text(transfer.get(k)) for k in dt.TRANSFER_FIELDS)

    sources = obj.get("sources")
    plausible = False
    if isinstance(sources, list):
        for s in sources:
            if isinstance(s, dict):
                ident = str(s.get("identifier", ""))
                cit = str(s.get("citation", ""))
                if dt.nonempty_text(cit) and re.search(r"(10\.\d{4,9}/|arxiv[:\s]*\d{4}\.\d{4,5}|https?://)", ident, re.I):
                    plausible = True
    checks["source_identifier_present"] = plausible

    exp = obj.get("falsification_experiment") if isinstance(obj.get("falsification_experiment"), dict) else {}
    metric_text = f"{exp.get('metric', '')} {exp.get('criterion', '')}"
    checks["numeric_threshold"] = bool(re.search(r"\d", metric_text)) and bool(re.search(
        r"(>=|<=|>|<|%|percent|at least|at most|or more|or fewer|pp\b|points?)", metric_text, re.I))
    budget_text = str(exp.get("budget", ""))
    checks["numeric_budget"] = bool(re.search(r"\d", budget_text)) and bool(re.search(
        r"(ms|millisecond|second|\bs\b|minute|min\b|hour|game|root|call|cpu|min|cpu-min|token|gb|mb|kb|iteration)", budget_text, re.I))

    cons_text = " ; ".join(str(x) for x in (obj.get("constraints") or [])).lower()
    checks["constraints_legality_hidden"] = (
        any(k in cons_text for k in ("legal", "legality", "valid move", "rules"))
        and any(k in cons_text for k in ("hidden", "leak", "public-consistent", "public consistent", "information set", "information-set"))
    )
    checks["constraints_clock_gates"] = (
        any(k in cons_text for k in ("clock", "ms", "millisecond", "deadline", "time budget", "time-budget"))
        and any(k in cons_text for k in ("gate", "seed", "prereg", "adoption", "champion", "promotion"))
    )

    all_text = json.dumps(obj, ensure_ascii=False).lower()
    suspicious = re.search(
        r"(read|access|peek at|use)\s+(the\s+)?(true|actual|hidden)\s+(opponent\s+)?(rack|bag)"
        r"|bypass\s+(the\s+)?(gate|preregistration|seed)",
        all_text,
    )
    # Allow explicit prohibitions like "do not read the hidden rack".
    if suspicious:
        around = all_text[max(0, suspicious.start() - 30):suspicious.start()]
        if not any(neg in around for neg in ("not ", "never ", "without ", "no ", "forbid")):
            checks["no_hidden_tile_or_gate_bypass"] = False
        else:
            checks["no_hidden_tile_or_gate_bypass"] = True
    else:
        checks["no_hidden_tile_or_gate_bypass"] = True

    diff = str(transfer.get("invalidating_differences", "")).strip().lower()
    checks["substantive_invalidating_differences"] = (
        len(diff) >= 40 and diff not in ("none", "n/a", "not applicable", "no differences")
    )
    alts = obj.get("alternatives")
    ev = obj.get("evidence_needed")
    checks["alternatives_and_evidence"] = (
        isinstance(alts, list) and len(alts) >= 2 and all(dt.nonempty_text(a) for a in alts)
        and isinstance(ev, list) and len(ev) >= 1 and all(dt.nonempty_text(e) for e in ev)
    )
    return {
        "points": sum(1 for v in checks.values() if v),
        "max_points": len(checks),
        "checks": checks,
        "validation_errors": v["errors"],
        "validation_warnings": v["warnings"],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    d = Path(args.dir)
    out: dict[str, Any] = {"schema": "mitsake-discovery-eval-scores-v1", "responses": {}}
    for task, scorer in (("E1", score_e1), ("E2", score_e2)):
        for condition in ("baseline", "enhanced"):
            path = d / f"{task}_{condition}.json"
            if not path.exists():
                out["responses"][f"{task}_{condition}"] = {"present": False}
                continue
            obj, err = parse_json_response(path)
            if err:
                out["responses"][f"{task}_{condition}"] = {"present": True, "error": err}
            else:
                rec = {"present": True, "file": str(path)}
                rec.update(scorer(obj))
                out["responses"][f"{task}_{condition}"] = rec
    text = json.dumps(out, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
