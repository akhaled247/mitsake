#!/usr/bin/env python3
"""Behavioral tests for the stage-aware research methodology and enforcement."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
RESEARCH = TOOLS.parent
ROOT = RESEARCH.parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(RESEARCH / "reliability"))
sys.path.insert(0, str(RESEARCH / "discovery" / "tools"))
sys.path.insert(0, str(RESEARCH / "foundation"))

import reliability_gate as rg  # noqa: E402
import discovery_tools as dt  # noqa: E402


def exploration_record(**overrides):
    rec = {
        "schema": "mitsake-exploration-record/v1",
        "research_stage": "exploration",
        "experiment_id": "EXPL-9001",
        "date": "2026-12-27",
        "claim_scope": "exploratory_only",
        "question": "Can a deeper search with a leaf-specific evaluator recover value despite earlier negative transfer?",
        "investigation": "Explicitly isolated privileged-oracle upper-bound diagnostic; exceeds production timing (12s/decision).",
        "observations": "Oracle selected a different action on 7/12 sampled decisions; estimated upper bound +0.4 points/decision; not a playable result.",
        "uncertainty": "Small convenience sample; privileged oracle information; no causal or competitive claim.",
        "privileged_information": True,
        "isolation": "privileged_diagnostic_only",
        "artifacts": ["docs/research/reliability/records/EXPL-9001-oracle.json"],
        "provenance": {"revision": "working-tree-fixture", "environment": "cpu fixture"},
        "next_step": "Design a public-information approximation and test recoverable value.",
    }
    rec.update(overrides)
    return rec


def mechanism_record(**overrides):
    rec = {
        "schema": "mitsake-mechanism-development-record/v1",
        "research_stage": "mechanism_development",
        "experiment_id": "DEV-9001",
        "date": "2026-12-27",
        "claim_scope": "mechanism_development_only",
        "hypothesis": "Combining mechanisms A and B resolves each one's independently observed limitation.",
        "mechanism": "Shared calibration + conditional activation of A when B uncertainty is low.",
        "assumptions": ["A and B failures were evaluator/complement-limited, not a shared impossibility"],
        "investigation": "Adaptive ablations A-only, B-only, A+B on matched local fixtures with cost measured.",
        "observations": "A+B changed 6/20 actions; A-only/B-only were inactive; runtime exceeds production clock.",
        "uncertainty": "Development cohort only; interaction could be noise; optimization path unproven.",
        "prior_experiment_ids": ["M9008", "M9009"],
        "material_differences": "Different representation/combination and conditional activation regime; not a retune of either failed configuration.",
        "artifacts": ["docs/research/reliability/records/DEV-9001.json"],
        "provenance": {"revision": "working-tree-fixture", "environment": "cpu fixture"},
        "next_step": "Optimize conditional activation and prepare a prospective confirmation design.",
    }
    rec.update(overrides)
    return rec


class StageRecordGateTests(unittest.TestCase):
    def test_exploration_permits_unconventional_expensive_privileged_probe(self):
        errs, warns = rg.check_record_data(exploration_record())
        self.assertEqual(errs, [], errs)

    def test_exploration_requires_minimum_provenance_but_not_confirmation_prereqs(self):
        for field in ("question", "investigation", "observations", "uncertainty", "artifacts", "provenance"):
            rec = exploration_record()
            rec.pop(field)
            errs, _ = rg.check_record_data(rec)
            self.assertTrue(errs, f"missing {field} should fail lightweight provenance")
        # Privileged flag requires explicit isolation.
        rec = exploration_record(isolation="")
        errs, _ = rg.check_record_data(rec)
        self.assertTrue(any("isolation" in e for e in errs))
        # No preregistration/statistics/power fields are required.
        self.assertNotIn("statistical", exploration_record())

    def test_mechanism_development_recombination_and_material_difference(self):
        self.assertEqual(rg.check_record_data(mechanism_record())[0], [])
        no_diff = mechanism_record()
        no_diff.pop("material_differences")
        errs, _ = rg.check_record_data(no_diff)
        self.assertTrue(any("material_differences" in e for e in errs))
        no_mech = mechanism_record()
        no_mech.pop("mechanism")
        no_mech.pop("hypothesis")
        errs2, _ = rg.check_record_data(no_mech)
        self.assertTrue(errs2)

    def test_stage_misclassification_and_bypass_rejected(self):
        mutations = [
            {"statistical": {"primary_metric": "mp", "preregistered": True}},
            {"seed_block": {"start": 1, "end": 2}},
            {"implementation_accepted": True},
            {"experiment_accepted": True},
            {"adoption_authorized": True},
            {"official_seeds_used": True},
            {"outcome": "accepted"},
            {"claim_scope": "confirmation_only"},
            {"claims": [{"text": "validated", "level": "Statistically validated"}]},
        ]
        for patch in mutations:
            rec = exploration_record(**patch)
            errs, _ = rg.check_record_data(rec)
            self.assertTrue(errs, f"bypass should fail: {patch}")
            self.assertTrue(any("stage misclassification" in e or "requires confirmation" in e for e in errs), errs)
        bad_stage = exploration_record(research_stage="pilot")
        errs, _ = rg.check_record_data(bad_stage)
        self.assertTrue(any("research_stage invalid" in e for e in errs))

    def _strict_record(self):
        return {
            "experiment_id": "M9100",
            "revision": "abc1234",
            "risk_tier": 0,
            "verified_after_final_edit": True,
            "claims": [{"text": "Fixture record", "level": "Unverified"}],
        }

    def test_confirmation_strict_workflow_preserved(self):
        rec = self._strict_record()
        self.assertEqual(rg.check_record_data(rec)[0], [])
        rec_missing_rev = dict(rec); rec_missing_rev.pop("revision")
        self.assertTrue(rg.check_record_data(rec_missing_rev)[0])
        rec_bad_tier = dict(rec, risk_tier=2)  # missing matrix/discrimination/review/diff audit
        self.assertTrue(rg.check_record_data(rec_bad_tier)[0])

    def test_confirmatory_evidence_contamination_rejected(self):
        base = self._strict_record()
        base["claims"] = [{
            "text": "Fixture statistically validated", "level": "Statistically validated",
            "evidence": {"command": "fixture", "artifact": "fixture.json", "result": "fixture",
                         "revision": "abc1234", "exit_code": 0},
        }]
        base["statistical"] = {
            "primary_metric": "match-point delta", "effect_size": 0.04,
            "ci_low": 0.01, "ci_high": 0.07,
            "independent_validation_seeds": "900101-900120",
            "preregistered": True, "stopping_rule": "fixed n", "outcome": "accepted",
        }
        errs, _ = rg.check_record_data(base)
        self.assertFalse(any("contamination" in e for e in errs), errs)
        contaminated = copy.deepcopy(base)
        contaminated["statistical"]["development_seeds"] = "900110-900130"
        errs2, _ = rg.check_record_data(contaminated)
        self.assertTrue(any("confirmatory evidence contamination" in e for e in errs2))
        touched = copy.deepcopy(base)
        touched["statistical"]["heldout_touched_during_development"] = True
        self.assertTrue(any("contamination" in e for e in rg.check_record_data(touched)[0]))

    def test_explicit_promotion_cannot_use_exploration_record(self):
        rec = exploration_record(implementation_accepted=True, research_stage="promotion")
        errs, _ = rg.check_record_data(rec)
        self.assertTrue(errs)
        self.assertTrue(any("experiment_id" in e or "revision" in e or "claims" in e for e in errs))
        # CLI round-trip: legitimate exploration exits 0; bypass exits 1.
        with tempfile.TemporaryDirectory() as td:
            good = Path(td) / "good.json"; good.write_text(json.dumps(exploration_record()), encoding="utf-8")
            bad = Path(td) / "bad.json"; bad.write_text(json.dumps(exploration_record(seed_block={"start": 1, "end": 2})), encoding="utf-8")
            script = str(RESEARCH / "reliability" / "reliability_gate.py")
            r1 = subprocess.run([sys.executable, script, "check-record", str(good)], capture_output=True, text=True, timeout=20)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertTrue(json.loads(r1.stdout)["ok"])
            r2 = subprocess.run([sys.executable, script, "check-record", str(bad)], capture_output=True, text=True, timeout=20)
            self.assertNotEqual(r2.returncode, 0)


class StageDocumentationReconciliationTests(unittest.TestCase):
    def test_authoritative_methodology_and_skills_are_aligned(self):
        method = RESEARCH / "METHODOLOGY.md"
        self.assertTrue(method.is_file())
        text = method.read_text(encoding="utf-8")
        for token in ("Exploration", "Mechanism development", "Confirmation", "Promotion",
                      "material difference", "privileged", "stage misclassification"):
            self.assertIn(token, text)
        for rel in ("AGENTS.md", "CONSTRAINTS.md", "TASK.md",
                    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
                    ".opencode/skills/scrabble-autonomous-research/SKILL.md",
                    ".opencode/skills/scrabble-autoresearch/SKILL.md",
                    ".opencode/skills/deepseek-research-reliability/SKILL.md",
                    ".opencode/skills/interdisciplinary-algorithm-discovery/SKILL.md",
                    ".opencode/skills/search-diagnostics/SKILL.md",
                    "docs/research/discovery/PROTOCOL.md"):
            txt = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
            self.assertIn("METHODOLOGY.md", txt, f"{rel} must reference authoritative methodology")
        # Conflicting pre-reform blanket instructions must not remain.
        auto = (ROOT / ".opencode/skills/scrabble-autoresearch/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Do not repeat `RESEARCH_LOG.md` FAIL", auto)
        self.assertNotIn("Preregister before inferential collection", auto)
        rti = (ROOT / ".opencode/skills/research-to-implementation/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Hypothesis freeze** — one knob", rti)
        self.assertNotIn("Do not repeat `RESEARCH_LOG.md` FAIL", rti)
        exp = (ROOT / ".opencode/skills/experimental-design/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("confirmation/promotion", exp)
        power = (ROOT / ".opencode/skills/statistical-power/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("confirmation/promotion", power)


if __name__ == "__main__":
    unittest.main(verbosity=2)
