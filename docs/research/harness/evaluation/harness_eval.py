#!/usr/bin/env python3
"""Deterministic evaluation for harness additions (evidence, position lab, foundation).

Runs isolated unit tests, live known-answer retrieval checks, compactness
measurements, and position-safety checks. No LLM calls, no writes to research
artifacts (only optional JSON results file).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT_DEFAULT = Path(__file__).resolve().parents[4]
TOOLS = ROOT_DEFAULT / "docs" / "research" / "tools"
sys.path.insert(0, str(TOOLS))


def run_tests(root: Path, suite: str) -> dict:
    t0 = time.perf_counter()
    r = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", suite, "-p", "test_*.py"],
        cwd=str(root), capture_output=True, text=True, timeout=180,
    )
    text = (r.stdout or "") + "\n" + (r.stderr or "")
    m = re.search(r"Ran (\d+) tests? in ([0-9.]+)s", text)
    ok = r.returncode == 0 and "OK" in text
    return {
        "suite": suite, "ok": ok, "returncode": r.returncode,
        "tests": int(m.group(1)) if m else None,
        "unittest_seconds": float(m.group(2)) if m else None,
        "wall_seconds": round(time.perf_counter() - t0, 3),
        "tail": "\n".join(text.strip().splitlines()[-4:]),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    import research_evidence as ev
    import position_lab as pl

    index = root / "docs" / "research" / "tools" / "index" / "research_index.sqlite"
    checks = []
    metrics = {}

    # 1. Unit tests (isolated fixtures)
    tests = [
        run_tests(root, "docs/research/tools/tests"),
        run_tests(root, "docs/research/discovery/tests"),
        run_tests(root, "docs/research/foundation/tests"),
        run_tests(root, "docs/research/context_hygiene/tests"),
        run_tests(root, "docs/research/workflow/tests"),
    ]
    checks.append({"name": "unit_tests", "ok": all(t["ok"] for t in tests),
                   "detail": f"{sum((t['tests'] or 0) for t in tests)} tests; "
                             f"{sum(t['wall_seconds'] for t in tests):.2f}s"})
    metrics["tests"] = tests

    # 1b. Autonomy-first matched workflow evaluation (isolated fixtures, no real seed mutation).
    autonomy = {"ok": False, "detail": "not run"}
    try:
        ar = subprocess.run([sys.executable, str(root / "docs/research/harness/evaluation/autonomy_first_eval.py"),
                             "--root", str(root)], cwd=str(root), capture_output=True, text=True, timeout=120)
        ad = json.loads(ar.stdout) if ar.stdout.strip() else {}
        autonomy = {
            "ok": ar.returncode == 0 and ad.get("cases_total") == ad.get("cases_passed"),
            "detail": f"{ad.get('cases_passed')}/{ad.get('cases_total')} cases; "
                      f"bootstrap {ad.get('instruction_metrics', {}).get('bootstrap_reduction_pct')}% smaller; "
                      f"skills {ad.get('instruction_metrics', {}).get('skills_reduction_pct')}% smaller",
            "report": ad,
        }
    except Exception as exc:
        autonomy = {"ok": False, "detail": f"autonomy eval failed: {exc}"}
    checks.append({"name": "autonomy_first_eval", "ok": bool(autonomy["ok"]), "detail": autonomy["detail"]})
    metrics["autonomy_first"] = autonomy.get("report") or {"error": autonomy["detail"]}

    # 2. Live evidence index queries (known answers from actual repository records)
    if not index.is_file():
        ev.build_index(root, index)
    con = ev.connect(index)
    try:
        def check_search(query, expected):
            t0 = time.perf_counter()
            rows = ev.search_docs(con, query, limit=8)
            sec = (time.perf_counter() - t0) * 1000
            exps = {r["experiment_id"] for r in rows if r.get("experiment_id")}
            text = ev.format_search(rows, query)
            return {"query": query, "ok": bool(exps & set(expected)), "expected_any": expected,
                    "returned_experiments": sorted(exps), "ms": round(sec, 2),
                    "output_chars": len(text)}

        s1 = check_search("paired sampling", ["M1466", "M1468"])
        s2 = check_search("opponent-leave utility", ["M1451", "M1460"])
        s3 = check_search("Pareto score leave exposure", ["M1472"])
        related = ev.related_evidence(con, "M1468", limit=5)
        rel_text = ev.format_related(related)
        closed = ev.closed_evidence(con, "depth-2", limit=6)
        closed_ids = [r["id"] for r in closed]
        ledger_rows = ev.ledger_rows(con, experiment="M1472", seed=None, status=None)
        ledger_by_seed = ev.ledger_rows(con, experiment=None, seed=20304312, status=None)
        evidence_checks = [
            {"name": "search_paired_sampling", "ok": s1["ok"], "detail": s1},
            {"name": "search_opponent_leave", "ok": s2["ok"], "detail": s2},
            {"name": "search_pareto_2026", "ok": s3["ok"], "detail": s3},
            {"name": "related_M1468", "ok": bool(related.get("ok") and related.get("outcome_class") == "no_advance"
                                                and related.get("artifacts") and related.get("seeds")),
             "detail": {"outcome_class": related.get("outcome_class"),
                        "artifacts": len(related.get("artifacts") or []),
                        "seeds": len(related.get("seeds") or []),
                        "related": [x["id"] for x in related.get("related_experiments") or []],
                        "output_chars": len(rel_text)}},
            {"name": "closed_depth2_has_M1469_or_M1471",
             "ok": bool({"M1469", "M1471"} & set(closed_ids)),
             "detail": {"ids": closed_ids}},
            {"name": "ledger_M1472_rows", "ok": bool(ledger_rows) and all(r["experiment_id"] == "M1472" for r in ledger_rows),
             "detail": {"rows": len(ledger_rows), "statuses": sorted({r["status"] for r in ledger_rows})}},
            {"name": "ledger_seed_20304312", "ok": len(ledger_by_seed) == 1 and ledger_by_seed[0]["experiment_id"] == "M1472",
             "detail": ledger_by_seed},
        ]
    finally:
        con.close()
    checks.extend(evidence_checks)
    metrics["evidence"] = {
        "index_bytes": index.stat().st_size if index.is_file() else 0,
        "ledger_query_chars": len(ev.format_ledger(ledger_rows)),
        "ledger_file_bytes": (root / "docs" / "plan" / "benchmark-seeds.md").stat().st_size,
        "related_M1468_chars": len(rel_text),
        "related_raw_files_bytes": sum(
            (root / p).stat().st_size for p in [
                "docs/research/EXPERIMENTS.jsonl",
                "ai-vault-scrabble/AI_Vault/experiments/M1468_results.md",
                "ai-vault-scrabble/AI_Vault/experiments/M1468_common_rack_pairing_confirmation_preregistration.md",
                "ai-vault-scrabble/AI_Vault/experiments/M1468_summary.json",
            ] if (root / p).is_file()),
        "search_output_chars": {x["query"]: x["output_chars"] for x in (s1, s2, s3)},
    }

    # 3. Live position lab checks
    lab_dir = root / "docs" / "research" / "position_lab"
    recs = pl.load_corpus(lab_dir / "positions.jsonl")
    val = pl.validate_corpus(recs) if recs else {"ok": False, "errors": ["missing corpus"], "records": 0}
    stats = pl.corpus_stats(recs) if recs else {}
    hidden_pv = {"board": [[None] * 15 for _ in range(15)], "rack": "AEIRSTX", "scores": [0, 0],
                 "bag_count": 10, "unseen": {}, "opponent_rack": "ZZZ"}
    hidden_errors = pl.validate_public_view(hidden_pv)
    pos_checks = [
        {"name": "position_lab_valid", "ok": bool(val.get("ok")), "detail": {"records": val.get("records"), "errors": len(val.get("errors") or [])}},
        {"name": "position_lab_splits", "ok": bool(stats.get("splits", {}).get("exploratory", 0) > 0 and stats.get("splits", {}).get("heldout", 0) > 0),
         "detail": stats.get("splits")},
        {"name": "position_lab_rejects_hidden_rack", "ok": any("opponent_rack" in e or "non-allowlisted" in e for e in hidden_errors),
         "detail": hidden_errors[:3]},
        {"name": "position_lab_has_categories", "ok": bool(stats.get("categories")), "detail": stats.get("categories")},
    ]
    checks.extend(pos_checks)
    metrics["position_lab"] = {"stats": stats, "validation": val,
                               "corpus_bytes": (lab_dir / "positions.jsonl").stat().st_size if (lab_dir / "positions.jsonl").is_file() else 0}

    # 4. Live deterministic context-hygiene check (archive, active docs, skills, untrusted scan, register)
    ctx_script = root / "docs" / "research" / "context_hygiene" / "context_hygiene.py"
    ctx = {}
    try:
        rr = subprocess.run([sys.executable, str(ctx_script), "check", "--json"],
                            cwd=str(root), capture_output=True, text=True, timeout=120)
        ctx = json.loads(rr.stdout) if rr.stdout.strip() else {"ok": False, "errors": [rr.stderr[-400:]]}
        if rr.returncode != 0 and ctx.get("ok"):
            ctx["ok"] = False
            ctx.setdefault("errors", []).append(f"context_hygiene exited {rr.returncode}")
    except Exception as exc:
        ctx = {"ok": False, "errors": [f"context_hygiene check failed: {exc}"]}
    cc = ctx.get("checks") or {}
    checks.append({
        "name": "context_hygiene",
        "ok": bool(ctx.get("ok")),
        "detail": {
            "errors": (ctx.get("errors") or [])[:10],
            "active_doc_sizes": (cc.get("active_documents") or {}).get("sizes"),
            "combined_task_current_bytes": (cc.get("active_documents") or {}).get("combined_task_current_bytes"),
            "active_skills": (cc.get("skills") or {}).get("active_count"),
            "archived_skill_roots": len((cc.get("skills") or {}).get("archived_expected") or []),
            "archive_entries": (cc.get("archive_integrity") or {}).get("entries"),
            "untrusted_scanned": (cc.get("untrusted_content_scan") or {}).get("scanned_files"),
            "untrusted_findings": len((cc.get("untrusted_content_scan") or {}).get("findings") or []),
        },
    })
    metrics["context_hygiene"] = {
        "all_ok": bool(ctx.get("ok")),
        "active_skills": (cc.get("skills") or {}).get("active_count"),
        "archived_skill_roots": len((cc.get("skills") or {}).get("archived_expected") or []),
        "archive_entries": (cc.get("archive_integrity") or {}).get("entries"),
        "active_doc_sizes": (cc.get("active_documents") or {}).get("sizes"),
    }

    out = {"schema": "mitsake-harness-eval-v1", "all_ok": all(c["ok"] for c in checks),
           "checks": checks, "metrics": metrics}
    text = json.dumps(out, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if out["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
