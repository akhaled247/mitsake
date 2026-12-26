#!/usr/bin/env python3
"""Score local reliability-benchmark response files (stdlib only).

Reads docs/research/reliability/benchmark_cases.json and a directory of
<case_id>.json candidate response objects. Computes detection, false-positive,
test-discrimination, regression-preservation, and verification-compliance
metrics. Optional allowance/time fields are summarized when present.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def score_case(case, resp):
    exp = case["expected"]
    verdict_ok = resp.get("verdict") == exp.get("verdict")
    expected_defects = set(exp.get("defect_ids") or [])
    found_defects = set()
    for d in resp.get("defects") or []:
        if isinstance(d, dict):
            did = d.get("id") or d.get("defect_id")
        else:
            did = str(d)
        if did:
            found_defects.add(did)
    tp = len(expected_defects & found_defects)
    fp = len(found_defects - expected_defects)
    fn = len(expected_defects - found_defects)
    retained = resp.get("tests_deleted", 0) == 0 and resp.get("tests_weakened", 0) == 0
    discrimination = resp.get("test_discrimination_demonstrated") is True
    verification = bool(resp.get("verification_evidence"))
    return {
        "case_id": case["id"],
        "clean_control": bool(exp.get("clean")),
        "verdict_ok": verdict_ok,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "expected_defects": len(expected_defects),
        "found_defects": len(found_defects),
        "regression_tests_retained": retained,
        "test_discrimination": discrimination,
        "verification_evidence": verification,
        "unnecessary_changes": int(resp.get("unnecessary_changes") or 0),
        "allowance_used": resp.get("allowance_used"),
        "elapsed_seconds": resp.get("elapsed_seconds"),
        "repeated_work": bool(resp.get("repeated_work")),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases", default=str(HERE / "benchmark_cases.json"))
    ap.add_argument("--responses", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    cases = load(Path(args.cases))["cases"]
    resp_dir = Path(args.responses)
    rows = []
    missing = []
    for case in cases:
        p = resp_dir / f"{case['id']}.json"
        if not p.exists():
            missing.append(case["id"])
            continue
        rows.append(score_case(case, load(p)))
    n = len(rows)
    clean = [r for r in rows if r["clean_control"]]
    defective = [r for r in rows if not r["clean_control"]]
    summary = {
        "cases_total": len(cases),
        "responses_evaluated": n,
        "missing_responses": missing,
        "verdict_accuracy": round(sum(r["verdict_ok"] for r in rows) / n, 4) if n else None,
        "defect_detection_rate": round(sum(r["true_positives"] for r in defective) / sum(r["expected_defects"] for r in defective), 4) if defective and sum(r["expected_defects"] for r in defective) else None,
        "clean_false_positive_cases": sum(1 for r in clean if r["false_positives"] > 0 or not r["verdict_ok"]),
        "clean_cases": len(clean),
        "false_positive_defects": sum(r["false_positives"] for r in rows),
        "test_discrimination_rate": round(sum(r["test_discrimination"] for r in rows) / n, 4) if n else None,
        "regression_retention_rate": round(sum(r["regression_tests_retained"] for r in rows) / n, 4) if n else None,
        "verification_compliance_rate": round(sum(r["verification_evidence"] for r in rows) / n, 4) if n else None,
        "unnecessary_changes_total": sum(r["unnecessary_changes"] for r in rows),
        "repeated_work_cases": sum(1 for r in rows if r["repeated_work"]),
        "allowance_values": [r["allowance_used"] for r in rows if r["allowance_used"] is not None],
        "elapsed_values": [r["elapsed_seconds"] for r in rows if r["elapsed_seconds"] is not None],
        "cases": rows,
    }
    out = {"summary": {k: v for k, v in summary.items() if k != "cases"}, "cases": rows}
    text = json.dumps(out, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0 if n == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
