#!/usr/bin/env python3
"""Deterministic before/after evaluation of the stage-aware research reform.

No LLM/network. Compares pre-reform strict behavior (unconditional confirmation
record/proposal contract) with current stage-aware behavior on representative
matched cases and reports always-loaded instruction-size overhead against a git
baseline. Outputs JSON; optional Markdown report is produced by the caller.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[3]
TOOLS = ROOT_DEFAULT / "docs" / "research" / "tools"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT_DEFAULT / "docs" / "research" / "reliability"))
sys.path.insert(0, str(ROOT_DEFAULT / "docs" / "research" / "discovery" / "tools"))

import reliability_gate as rg  # noqa: E402
import discovery_tools as dt  # noqa: E402


def exploration(**extra):
    r = {
        "research_stage": "exploration", "experiment_id": "EXPL-9001", "date": "2026-12-27",
        "question": "Can a different evaluator rescue deeper search where earlier transfer failed?",
        "investigation": "Isolated privileged-oracle upper-bound diagnostic exceeding production timing.",
        "observations": "Upper bound estimated on 12 sampled decisions; not playable.",
        "uncertainty": "Small sample; privileged oracle; no competitive claim.",
        "privileged_information": True, "isolation": "privileged_diagnostic_only",
        "artifacts": ["docs/research/reliability/records/EXPL-9001.json"],
        "provenance": {"revision": "working-tree-base", "environment": "fixture"},
        "next_step": "Design public-information approximation.",
    }
    r.update(extra)
    return r


def development(**extra):
    r = {
        "research_stage": "mechanism_development", "experiment_id": "DEV-9001", "date": "2026-12-27",
        "hypothesis": "Combining A+B resolves each failed mechanism's limitation.",
        "mechanism": "Shared calibration with conditional A activation.",
        "assumptions": ["Earlier failures were evaluator/complement limited"],
        "investigation": "Adaptive ablations and interaction probe on local fixtures.",
        "observations": "A+B shows interaction on 6/20 matched fixtures; clock exceeds production.",
        "uncertainty": "Development-only; optimization path unproven.",
        "prior_experiment_ids": ["M9008", "M9009"],
        "material_differences": "Different representation/combination/activation; not retuning either failed config.",
        "artifacts": ["docs/research/reliability/records/DEV-9001.json"],
        "provenance": {"revision": "working-tree-base", "environment": "fixture"},
        "next_step": "Optimize conditional activation; prepare prospective confirmation.",
    }
    r.update(extra)
    return r


def strict_record(**extra):
    r = {
        "experiment_id": "M9100", "revision": "abc1234", "risk_tier": 0,
        "verified_after_final_edit": True,
        "claims": [{"text": "Confirmation fixture", "level": "Unverified"}],
    }
    r.update(extra)
    return r


def confirmation_stats(**extra):
    rec = strict_record()
    rec["claims"] = [{
        "text": "Statistically validated fixture", "level": "Statistically validated",
        "evidence": {"command": "fixture", "artifact": "fixture.json", "result": "fixture",
                     "revision": "abc1234", "exit_code": 0},
    }]
    rec["statistical"] = {
        "primary_metric": "match-point delta", "effect_size": 0.04, "ci_low": 0.01, "ci_high": 0.07,
        "independent_validation_seeds": "900101-900120", "preregistered": True,
        "stopping_rule": "fixed n", "outcome": "accepted",
    }
    rec.update(extra)
    return rec


def result(ok: bool, errors: list[str]) -> dict:
    return {"accepted": bool(ok), "error_count": len(errors), "first_error": errors[0] if errors else None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()

    cases = []
    def add_case(name, before_ok, after_errs, expect_after, intent):
        after = result(not after_errs, after_errs)
        cases.append({
            "case": name, "intent": intent,
            "before": {"accepted": before_ok},
            "after": after,
            "expected_after_accept": expect_after,
            "passed": after["accepted"] == expect_after,
        })

    # Before-reform policy applied strict confirmation rules unconditionally to records.
    def before_record(rec):
        errs, _ = rg._check_confirmatory_record_data(rec)
        return not errs

    rec = exploration()
    add_case("exploration_unconventional_privileged_expensive", before_record(rec),
             rg.check_record_data(rec)[0], True,
             "previously blocked by risk-tier/prereg/validation requirements; now admitted as exploratory provenance")

    rec = development()
    add_case("mechanism_development_complementary_combination", before_record(rec),
             rg.check_record_data(rec)[0], True,
             "joint complementary mechanism exploration previously blocked by confirmation tier/matrix requirements; now admitted")

    rec = exploration(seed_block={"start": 1, "end": 2})
    add_case("exploration_label_with_official_seed_block", before_record(rec),
             rg.check_record_data(rec)[0], False,
             "stage misclassification/bypass must remain rejected")

    rec = exploration(statistical={"primary_metric": "mp", "preregistered": True})
    add_case("exploration_label_with_statistical_confirmation_block", before_record(rec),
             rg.check_record_data(rec)[0], False,
             "confirmation statistics cannot be laundered as exploration")

    rec = exploration(implementation_accepted=True)
    add_case("exploration_label_with_promotion_acceptance", before_record(rec),
             rg.check_record_data(rec)[0], False,
             "promotion acceptance cannot be claimed from exploration")

    rec = confirmation_stats(development_seeds="900110-900130")
    # Legacy strict validator did not check development/validation seed overlap;
    # simulate its behavior on the old input (without the new overlap field).
    legacy_copy = json.loads(json.dumps(rec))
    legacy_copy["statistical"].pop("development_seeds", None)
    add_case("confirmation_overlapping_development_validation_seeds",
             before_record(legacy_copy), rg.check_record_data(rec)[0], False,
             "old validator accepted non-empty independent seeds; new gate rejects development/validation seed overlap")

    rec = confirmation_stats()
    rec["statistical"]["heldout_touched_during_development"] = True
    legacy_copy = json.loads(json.dumps(rec))
    legacy_copy["statistical"].pop("heldout_touched_during_development", None)
    add_case("confirmation_heldout_contaminated", before_record(legacy_copy),
             rg.check_record_data(rec)[0], False,
             "held-out contamination flag is now rejected explicitly")

    rec = strict_record()
    add_case("confirmation_valid_fixture_preserved", before_record(rec),
             rg.check_record_data(rec)[0], True,
             "existing strict workflow remains valid")

    rec = confirmation_stats()
    add_case("confirmation_preregistered_fresh_seed_fixture_preserved", before_record(rec),
             rg.check_record_data(rec)[0], True,
             "valid statistical confirmation remains valid")

    # Proposal stage proportionality.
    exp_prop = {"id": "EXP-1", "research_stage": "exploration",
                "focal_question": "Can a different representation avoid the previous transfer failure?",
                "hypothesis": "Representation change alters the mechanism."}
    before_prop = dt.validate_proposal(exp_prop, stage="confirmation")
    after_prop = dt.validate_proposal(exp_prop, stage="exploration")
    cases.append({
        "case": "proposal_exploration_lightweight_contract",
        "intent": "exploration proposal previously needed the full math/transfer contract; now needs lightweight structure",
        "before": {"accepted": before_prop["ok"]},
        "after": {"accepted": after_prop["ok"], "error_count": len(after_prop["errors"]),
                  "warning_count": len(after_prop["warnings"]),
                  "first_error": after_prop["errors"][0] if after_prop["errors"] else None},
        "expected_after_accept": True,
        "passed": after_prop["ok"],
    })
    conf_bad = dt.validate_proposal(exp_prop, stage="confirmation")
    cases.append({
        "case": "proposal_confirmation_strict_contract_preserved",
        "intent": "undeveloped proposal cannot pass strict confirmation contract",
        "before": {"accepted": False},
        "after": {"accepted": conf_bad["ok"], "error_count": len(conf_bad["errors"]),
                  "first_error": conf_bad["errors"][0] if conf_bad["errors"] else None},
        "expected_after_accept": False,
        "passed": not conf_bad["ok"],
    })

    # Instruction overhead versus git base (active always-loaded files and edited skills).
    overhead = []
    tracked = ["AGENTS.md", "CONSTRAINTS.md", "TASK.md",
               "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
               "docs/research/METHODOLOGY.md",
               ".opencode/skills/scrabble-autonomous-research/SKILL.md",
               ".opencode/skills/scrabble-autoresearch/SKILL.md",
               ".opencode/skills/deepseek-research-reliability/SKILL.md",
               ".opencode/skills/interdisciplinary-algorithm-discovery/SKILL.md",
               ".opencode/skills/experimental-design/SKILL.md",
               ".opencode/skills/statistical-power/SKILL.md",
               ".opencode/skills/match-experiment/SKILL.md",
               ".opencode/skills/research-to-implementation/SKILL.md",
               ".opencode/skills/engine-strength/SKILL.md",
               ".opencode/skills/champion-promotion/SKILL.md",
               "docs/research/discovery/PROTOCOL.md"]
    total_before = total_after = 0
    bootstrap_paths = {"AGENTS.md", "CONSTRAINTS.md", "TASK.md",
                       "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md"}
    boot_before = boot_after = selective_before = selective_after = 0
    for rel in tracked:
        p = root / rel
        after_sz = p.stat().st_size if p.is_file() else 0
        try:
            r = subprocess.run(["git", "-C", str(root), "show", f"{args.base}:{rel}"],
                               capture_output=True, timeout=10)
            if r.returncode == 0:
                before_sz = len(r.stdout)
            elif rel == "docs/research/METHODOLOGY.md":
                before_sz = 0
            else:
                before_sz = None
        except Exception:
            before_sz = 0 if rel == "docs/research/METHODOLOGY.md" else None
        if before_sz is not None:
            total_before += before_sz; total_after += after_sz
            if rel in bootstrap_paths:
                boot_before += before_sz; boot_after += after_sz
            else:
                selective_before += before_sz; selective_after += after_sz
        overhead.append({"path": rel, "before_bytes": before_sz, "after_bytes": after_sz,
                         "delta_bytes": (after_sz - before_sz) if before_sz is not None else None})
    base_commit = None
    try:
        rr = subprocess.run(["git", "-C", str(root), "rev-parse", args.base],
                            capture_output=True, text=True, timeout=10)
        if rr.returncode == 0:
            base_commit = rr.stdout.strip()
    except Exception:
        pass
    report = {
        "schema": "mitsake-stage-aware-reform-evaluation/v1",
        "base_ref": args.base,
        "base_commit": base_commit,
        "cases_total": len(cases),
        "cases_passed": sum(1 for c in cases if c["passed"]),
        "legitimate_newly_admitted": [c["case"] for c in cases
                                      if not c["before"]["accepted"] and c["after"]["accepted"] and c["expected_after_accept"]],
        "invalid_or_risky_still_rejected": [c["case"] for c in cases
                                             if not c["after"]["accepted"] and not c["expected_after_accept"]],
        "preserved_valid_cases": [c["case"] for c in cases
                                  if c["before"]["accepted"] and c["after"]["accepted"] and c["expected_after_accept"]],
        "cases": cases,
        "overhead": {
            "tracked_files": len(overhead),
            "before_bytes": total_before, "after_bytes": total_after,
            "delta_bytes": total_after - total_before,
            "delta_approx_tokens_chars_div4": round((total_after - total_before) / 4.0, 1),
            "bootstrap_always_loaded_before_bytes": boot_before,
            "bootstrap_always_loaded_after_bytes": boot_after,
            "bootstrap_delta_bytes": boot_after - boot_before,
            "selective_skills_docs_before_bytes": selective_before,
            "selective_skills_docs_after_bytes": selective_after,
            "selective_delta_bytes": selective_after - selective_before,
            "files": overhead,
        },
        "limitations": [
            "Behavioral cases are deterministic fixtures, not measurements of research success or Astra allowance.",
            "Instruction-byte overhead includes selectively loaded skills; only AGENTS/TASK/AGENT_CURRENT/CONSTRAINTS are default bootstrap.",
            "No competitive strength claim; confirmation/promotion safeguards are preserved and regression-tested.",
        ],
    }
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if all(c["passed"] for c in cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
