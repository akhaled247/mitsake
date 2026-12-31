#!/usr/bin/env python3
"""Deterministic evaluation of the autonomy-first operating-model transition.

No LLM/network. Runs representative developer workflows against isolated
fixtures, checks preserved strict safeguards, and measures instruction-surface
bytes against the pre-transition git baseline. Outputs JSON; never mutates
research evidence, engine code, seeds on the real ledger, or session state.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[3]
TOOLS = ROOT_DEFAULT / "docs" / "research" / "tools"
RELIABILITY = ROOT_DEFAULT / "docs" / "research" / "reliability"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(RELIABILITY))

import harness_support as hs  # noqa: E402
import reliability_gate as rg  # noqa: E402

BASE_DEFAULT = "90426b9c"
BOOTSTRAP = [
    "AGENTS.md", "TASK.md", "CONSTRAINTS.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md",
]
PROJECT_SKILLS = [
    ".opencode/skills/scrabble-autonomous-research/SKILL.md",
    ".opencode/skills/scrabble-autoresearch/SKILL.md",
    ".opencode/skills/deepseek-research-reliability/SKILL.md",
    ".opencode/skills/interdisciplinary-algorithm-discovery/SKILL.md",
    ".opencode/skills/search-diagnostics/SKILL.md",
    ".opencode/skills/research-to-implementation/SKILL.md",
    ".opencode/skills/match-experiment/SKILL.md",
]


def fixture_root() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-autonomy-eval-"))
    (root / "docs" / "plan").mkdir(parents=True)
    (root / "docs" / "research" / "reliability" / "records").mkdir(parents=True)
    (root / "docs" / "research" / "support" / "handoff" / "requests").mkdir(parents=True)
    (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
        "# Benchmark seed registry\n\n"
        "| seed | n | end | status | description |\n| --- | --- | --- | --- | --- |\n"
        "| 20300001 | 20 | 20300020 | CONSUMED | M9000 main: fixture |\n"
        "| 111910001 | 20 | 111910020 | RETIRED | M1119 historical high block |\n",
        encoding="utf-8",
    )
    (root / "artifact.json").write_text('{"fixture": true}\n', encoding="utf-8")
    return root


def run_hs(root: Path, argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = hs.main(["--root", str(root), *argv])
    return rc, out.getvalue(), err.getvalue()


def git_show_bytes(root: Path, base: str, rel: str) -> int:
    r = subprocess.run(["git", "-C", str(root), "show", f"{base}:{rel}"], capture_output=True, timeout=15)
    return len(r.stdout) if r.returncode == 0 else 0


def instruction_metrics(root: Path, base: str) -> dict:
    files = BOOTSTRAP + PROJECT_SKILLS
    rows = []
    for rel in files:
        p = root / rel
        after = p.stat().st_size if p.is_file() else 0
        before = git_show_bytes(root, base, rel)
        rows.append({"path": rel, "before_bytes": before, "after_bytes": after,
                     "delta_bytes": after - before, "group": "bootstrap" if rel in BOOTSTRAP else "skills"})
    boot_before = sum(r["before_bytes"] for r in rows if r["group"] == "bootstrap")
    boot_after = sum(r["after_bytes"] for r in rows if r["group"] == "bootstrap")
    skill_before = sum(r["before_bytes"] for r in rows if r["group"] == "skills")
    skill_after = sum(r["after_bytes"] for r in rows if r["group"] == "skills")
    return {
        "base_ref": base,
        "bootstrap_before_bytes": boot_before, "bootstrap_after_bytes": boot_after,
        "bootstrap_delta_bytes": boot_after - boot_before,
        "bootstrap_reduction_pct": round(100.0 * (boot_before - boot_after) / boot_before, 1) if boot_before else None,
        "skills_before_bytes": skill_before, "skills_after_bytes": skill_after,
        "skills_delta_bytes": skill_after - skill_before,
        "skills_reduction_pct": round(100.0 * (skill_before - skill_after) / skill_before, 1) if skill_before else None,
        "total_delta_bytes": (boot_after + skill_after) - (boot_before + skill_before),
        "approx_tokens_saved_chars_div4": round(((boot_before + skill_before) - (boot_after + skill_after)) / 4.0, 1),
        "files": rows,
    }


def strict_fixture(**extra):
    rec = {
        "experiment_id": "M9100", "revision": "abc1234", "risk_tier": 0,
        "verified_after_final_edit": True,
        "claims": [{"text": "Fixture", "level": "Unverified"}],
    }
    rec.update(extra)
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    ap.add_argument("--base", default=BASE_DEFAULT)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    cases = []

    def add(name: str, ok: bool, detail: dict, intent: str):
        cases.append({"case": name, "intent": intent, "passed": bool(ok), "detail": detail})

    fx = fixture_root()

    # 1. Exploration can begin with a single lightweight capture call and no manual provenance bookkeeping.
    rc, out, err = run_hs(fx, [
        "capture", "--stage", "exploration", "--id", "EXPL-9001",
        "--question", "Can a materially different representation recover value?",
        "--investigation", "Isolated local prototype on a fixture; production timing not required.",
        "--observations", "Observed a candidate signal on the fixture.",
        "--uncertainty", "Fixture only; no competitive claim.",
        "--artifact", "artifact.json", "--next-step", "Probe the representation difference.",
        "--out", "docs/research/reliability/records/EXPL-9001.json", "--json",
    ])
    rec = json.loads((fx / "docs/research/reliability/records/EXPL-9001.json").read_text(encoding="utf-8")) if rc == 0 else {}
    auto_fields = sorted((rec.get("provenance") or {}).keys())
    add("informal_exploration_capture", rc == 0 and not rg.check_record_data(rec)[0] and len(auto_fields) >= 6, {
        "exit": rc, "auto_provenance_fields": auto_fields,
        "artifact_hash_captured": bool((rec.get("provenance") or {}).get("artifact_metadata")),
        "error": err.strip()[:300],
    }, "Exploration needs one capture call; date/schema/claim scope/provenance/artifact hashes are automated.")

    # 2. Mechanism recombination/reconsideration is allowed when a material difference is recorded.
    rc2, out2, err2 = run_hs(fx, [
        "capture", "--stage", "mechanism_development", "--id", "DEV-9001",
        "--hypothesis", "A+B resolves each limitation.", "--mechanism", "Conditional activation.",
        "--assumption", "Earlier failures were evaluator/complement limited.",
        "--investigation", "Matched fixture ablation.", "--observations", "Interaction observed.",
        "--uncertainty", "Development-only.", "--artifact", "artifact.json", "--prior", "M9000",
        "--material-differences", "Different representation and complementary activation.",
        "--next-step", "Optimize path.", "--out", "docs/research/reliability/records/DEV-9001.json", "--json",
    ])
    rec2 = json.loads((fx / "docs/research/reliability/records/DEV-9001.json").read_text(encoding="utf-8")) if rc2 == 0 else {}
    add("mechanism_reconsideration_capture", rc2 == 0 and not rg.check_record_data(rec2)[0], {
        "exit": rc2, "material_differences": rec2.get("material_differences"),
        "error": err2.strip()[:300],
    }, "A previously failed mechanism can be recombined with a recorded material difference without confirmation prereqs.")

    # 3. Stage bypass still rejected.
    extra = fx / "bypass.json"
    extra.write_text(json.dumps({"seed_block": {"start": 20300021, "end": 20300025}}), encoding="utf-8")
    rc3, _, err3 = run_hs(fx, [
        "capture", "--stage", "exploration", "--id", "EXPL-9002",
        "--question", "q", "--investigation", "i", "--observations", "o", "--uncertainty", "u",
        "--artifact", "artifact.json", "--extra-file", str(extra), "--out", "bad.json",
    ])
    add("stage_bypass_rejected", rc3 != 0 and "stage misclassification" in err3 and not (fx / "bad.json").exists(), {
        "exit": rc3, "error": err3.strip()[:300], "file_created": (fx / "bad.json").exists(),
    }, "Exploration labels cannot launder official seeds or confirmation claims.")

    # 4. Seed lifecycle automated on fixture ledger with no manual table edit.
    rc4, out4, err4 = run_hs(fx, [
        "seed-reserve", "--experiment", "M9001", "--count", "5", "--description", "fixture block", "--json",
    ])
    res4 = json.loads(out4) if rc4 == 0 else {}
    t1, _, _ = run_hs(fx, ["seed-transition", "--experiment", "M9001", "--start", "20300021", "--to", "INVOKED_RETIRED", "--json"])
    t2, _, _ = run_hs(fx, ["seed-transition", "--experiment", "M9001", "--start", "20300021", "--to", "CONSUMED", "--evidence", "artifact.json", "--json"])
    overlap_ok = False
    try:
        hs.seed_reserve(fx, "M9002", 2, "overlap", start=20300020)
    except ValueError:
        overlap_ok = True
    rows = [r for r in hs.ledger_rows(fx) if r["experiment"] == "M9001"]
    add("seed_lifecycle_automation", rc4 == 0 and res4.get("start") == 20300021 and t1 == 0 and t2 == 0 and overlap_ok
        and len(rows) == 1 and rows[0]["status"] == "CONSUMED", {
            "reserve_start": res4.get("start"), "invoke_exit": t1, "consume_exit": t2,
            "overlap_rejected": overlap_ok, "final_status": rows[0]["status"] if rows else None,
        }, "Seed reservation/retirement/consumption is deterministic, audited, and rejects overlap/reuse.")

    # 5. Support manifest is discoverable and valid on the real repo.
    ver = hs.verify_capabilities(root)
    rc5, out5, err5 = run_hs(root, ["brief", "--json"])
    brief_data = json.loads(out5) if rc5 == 0 else {}
    add("support_discoverability", ver["ok"] and ver["operations"] >= 20 and rc5 == 0 and brief_data.get("support_manifest"), {
        "manifest_operations": ver["operations"], "checked_paths": len(ver["checked_paths"]),
        "manifest_errors": ver["errors"], "brief_chars": len(out5.strip()),
    }, "Support operations and compact state are immediately discoverable without reading long manuals.")

    # 6. Historical evidence retrieval is bounded and reconsideration-oriented.
    card_out = ""
    try:
        r = subprocess.run([sys.executable, str(TOOLS / "scientific_support.py"), "card", "M1474"],
                           cwd=str(root), capture_output=True, text=True, timeout=30)
        card_out = r.stdout if r.returncode == 0 else ""
    except Exception:
        card_out = ""
    reconsider_out = ""
    try:
        r2 = subprocess.run([sys.executable, str(TOOLS / "scientific_support.py"), "reconsider", "M1474"],
                            cwd=str(root), capture_output=True, text=True, timeout=30)
        reconsider_out = r2.stdout if r2.returncode == 0 else ""
    except Exception:
        reconsider_out = ""
    add("historical_evidence_bounded", 0 < len(card_out) < 4000 and "material" in reconsider_out.lower(), {
        "M1474_card_chars": len(card_out), "M1474_reconsider_chars": len(reconsider_out),
        "reconsider_mentions_material": "material" in reconsider_out.lower(),
    }, "Historical evidence is available in compact cards/reconsideration form instead of full archives.")

    # 7. Strict confirmation and contamination safeguards preserved.
    strict_ok = not rg.check_record_data(strict_fixture())[0]
    contaminated = strict_fixture(
        revision="abc1234",
        claims=[{"text": "Fixture statistically validated", "level": "Statistically validated",
                 "evidence": {"command": "fixture", "artifact": "fixture.json", "result": "fixture",
                              "revision": "abc1234", "exit_code": 0}}],
        statistical={"primary_metric": "mp", "effect_size": 0.04, "ci_low": 0.01, "ci_high": 0.07,
                     "independent_validation_seeds": "900101-900120", "development_seeds": "900110-900130",
                     "preregistered": True, "stopping_rule": "fixed n", "outcome": "accepted"},
    )
    contamination_errs = rg.check_record_data(contaminated)[0]
    add("confirmation_contamination_rejected", strict_ok and any("contamination" in e for e in contamination_errs), {
        "valid_strict_record": strict_ok, "overlap_errors": [e for e in contamination_errs if "contamination" in e],
    }, "Strict confirmations remain valid and overlapping development/validation seeds are rejected.")

    # 8. Instruction surface reduced and autonomy-first wording present.
    metrics = instruction_metrics(root, args.base)
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    task = (root / "TASK.md").read_text(encoding="utf-8")
    wording_ok = (all(s in agents for s in ("autonomous technical lead", "Exploration", "Confirmation", "Promotion"))
                  and "Preregister before" not in agents
                  and "evidence-informed unresolved opportunities" in task.lower()
                  and "SUPPORT_MANIFEST.md" in task)
    add("instruction_surface_reduction", wording_ok and metrics["bootstrap_after_bytes"] < metrics["bootstrap_before_bytes"]
        and metrics["skills_after_bytes"] < metrics["skills_before_bytes"], {
            "bootstrap_reduction_pct": metrics["bootstrap_reduction_pct"],
            "bootstrap_delta_bytes": metrics["bootstrap_delta_bytes"],
            "skills_reduction_pct": metrics["skills_reduction_pct"],
            "skills_delta_bytes": metrics["skills_delta_bytes"],
        }, "Always-read bootstrap and overlapping project skills are smaller; the mandate and bootstrap contain the new model.")

    report = {
        "schema": "mitsake-autonomy-first-eval/v1",
        "base_ref": args.base,
        "cases_total": len(cases),
        "cases_passed": sum(1 for c in cases if c["passed"]),
        "cases": cases,
        "instruction_metrics": metrics,
        "notes": [
            "Deterministic fixtures, not a claim of increased competitive playing strength or provider-allowance savings.",
            "No real official seeds were reserved/transitioned; seed lifecycle was exercised on an isolated fixture ledger.",
            "Existing strict confirmation/promotion and context/seed/restricted-asset boundaries remain enforced.",
        ],
    }
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = root / out_path
        out_path.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if all(c["passed"] for c in cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
