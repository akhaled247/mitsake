#!/usr/bin/env python3
"""Known-answer tests for deterministic discovery_tools.py (stdlib unittest)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))

import discovery_tools as dt  # noqa: E402


class JsonlAndOutcomeTests(unittest.TestCase):
    def test_concatenated_and_malformed_jsonl(self):
        text = '{"a":1}{"a":2}\n{bad json\n{"a":3}\n'
        objs, issues = dt.iter_json_objects(text)
        self.assertEqual([o["a"] for o in objs], [1, 2, 3])
        self.assertEqual(len(issues), 1)
        self.assertIn("line 2", issues[0])

    def test_outcome_classification_examples(self):
        cases = {
            "screen gate passed; no adoption; advance to M1418 confirmation": "pending_validation",
            "screen gate passed; advance to independent confirmation only": "pending_validation",
            "closed / confirmation gate failed; no default change": "no_advance",
            "closed / regressed; no advance; table not retuned": "no_advance",
            "closed / screen gate failed on spread; no advance": "no_advance",
            "closed / integrity stop, no outcome analysis": "invalid_or_aborted",
            "closed / integrity defect demonstrated": "diagnostic",
            "closeout - infrastructure failure": "invalid_or_aborted",
            "closed / inconclusive result": "inconclusive",
            "Actionable failure mode: 4-trial selection instability": "diagnostic",
            "accepted and adopted": "accepted",
            "aborted at preflight": "invalid_or_aborted",
            "": "unrecorded",
        }
        for text, expected in cases.items():
            self.assertEqual(dt.classify_outcome(text), expected, text)


class TriggerTests(unittest.TestCase):
    def _rec(self, exp, outcome, mechanism, date="2026-12-26", metrics=None):
        return {"experiment": exp, "date": date, "hypothesis": mechanism,
                "mechanism": mechanism, "outcome": outcome,
                "metrics": metrics or {}}

    def test_healthy_history_has_no_trigger(self):
        records = [
            self._rec("M1", "closed / confirmation gate failed", "paired sampling"),
            self._rec("M2", "screen gate passed; advance to confirmation", "paired sampling"),
            self._rec("M3", "accepted and adopted", "paired sampling"),
        ]
        out = dt.scan_triggers(records, window=10, no_advance_streak=3)
        self.assertFalse(out["triggered"])
        self.assertEqual(out["recommended_action"], "No stagnation trigger fired; continue the active research route.")

    def test_stagnation_triggers_and_noninterrupting_recommendation(self):
        records = [
            self._rec("M10", "screen gate passed; advance to confirmation", "common-rack paired trial sampling"),
            self._rec("M11", "confirmation gate failed; no advance", "common-rack paired trial sampling"),
            self._rec("M12", "screen gate passed; advance to confirmation", "full depth-2 6x4"),
            self._rec("M13", "screen gate failed; no advance", "focused depth-2 top-3x8"),
            self._rec("M14", "screen gate failed; no advance", "full depth-2 6x4"),
            self._rec("M15", "closed / no advance", "paired sampling"),
        ]
        out = dt.scan_triggers(records, window=10, no_advance_streak=3)
        ids = {t["id"] for t in out["triggers"]}
        self.assertTrue(out["triggered"])
        self.assertIn("no_accepted_in_window", ids)
        self.assertIn("consecutive_no_advance", ids)
        self.assertIn("repeated_screen_confirmation_failure", ids)
        self.assertIn("repeated_closed_directions", ids)
        self.assertIn("never interrupt", out["recommended_action"].lower())
        # Two directions are detected despite different wording.
        self.assertGreaterEqual(out["direction_summary"]["depth2_search"]["no_advance"], 2)

    def test_diagnostic_drift_and_parse_issue_resilience(self):
        records = [
            self._rec("M20", "diagnostic postmortem", "endgame"),
            self._rec("M21", "closed / integrity stop", "endgame"),
            self._rec("M22", "diagnostic activation", "endgame"),
            self._rec("M23", "closed / inconclusive", "endgame"),
            self._rec("M24", "closed / no advance", "endgame"),
            self._rec("M25", "closed / no advance", "endgame"),
        ]
        out = dt.scan_triggers(records, window=10, no_advance_streak=3)
        ids = {t["id"] for t in out["triggers"]}
        self.assertIn("diagnostic_or_invalid_drift", ids)

    def test_real_register_parse_handles_current_shape(self):
        path = dt.DEFAULT_EXPERIMENTS
        if not path.exists():
            self.skipTest("no repository experiment register")
        records, issues = dt.load_experiments(path)
        self.assertGreater(len(records), 0)


class ProposalValidationTests(unittest.TestCase):
    def valid_proposal(self, transfer=True):
        p = {
            "id": "T-1",
            "focal_question": "Does adaptive sampling reduce selection variance under equal clock?",
            "representation": "POMDP belief-state root selection",
            "assumptions": ["worlds are public-consistent", "cost is measured decision time"],
            "variables": [{"symbol": "Delta", "meaning": "paired match-point effect"}],
            "objective": "maximize expected match points under the 2000ms clock",
            "constraints": ["legal plays only", "no hidden-information leakage", "fixed seed ledger"],
            "derivation": ["Define sample estimator", "Bound variance under paired draws"],
            "prediction": "paired-variance reduction >= 10% at equal calls",
            "falsification_experiment": {
                "change": "shared sampled worlds across candidates",
                "metric": "sample variance of action value",
                "criterion": "variance reduction >= 10% on 12 fresh roots",
                "budget": "2 CPU-minutes, no Macondo seeds",
            },
            "alternatives": ["pure random tie-breaking", "deterministic value iteration"],
            "evidence_needed": ["independent replay", "fresh-root replication"],
        }
        if transfer:
            p["transfer"] = {f: f"synthetic {f}" for f in dt.TRANSFER_FIELDS}
        return p

    def test_valid_math_and_transfer_proposals(self):
        p = self.valid_proposal(transfer=True)
        self.assertTrue(dt.validate_proposal(p, require_transfer=True)["ok"])
        p2 = self.valid_proposal(transfer=False)
        self.assertTrue(dt.validate_proposal(p2, require_transfer=False)["ok"])
        r = dt.validate_proposal(p2, require_transfer=True)
        self.assertFalse(r["ok"])
        self.assertTrue(any("transfer object" in e for e in r["errors"]))

    def test_missing_fields_and_shallow_transfer_flagged(self):
        p = self.valid_proposal(transfer=True)
        del p["assumptions"]
        p["alternatives"] = ["only one"]
        p["transfer"]["invalidating_differences"] = "none"
        r = dt.validate_proposal(p, require_transfer=True)
        self.assertFalse(r["ok"])
        joined = " | ".join(r["errors"])
        self.assertIn("assumptions", joined)
        self.assertIn("alternatives", joined)
        self.assertTrue(any("hidden perfect-information" in w for w in r["warnings"]))

    def test_stage_proportional_proposal_validation_permits_exploration_and_blocks_bypass(self):
        exp = {"id": "EXP-001", "research_stage": "exploration",
               "focal_question": "Can a substantially different evaluator change the deeper-search transfer failure?",
               "hypothesis": "Earlier depth-2 failure may be evaluator-limited rather than depth-limited.",
               "next_probe": "Compare evaluator variants on a small frozen diagnostic set."}
        r = dt.validate_proposal(exp, stage="exploration")
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["research_stage"], "exploration")
        self.assertTrue(any("optional" in w for w in r["warnings"]))
        # Same undeveloped proposal cannot masquerade as confirmation.
        r2 = dt.validate_proposal(exp, stage="confirmation")
        self.assertFalse(r2["ok"])
        self.assertIn("research_stage mismatch", " | ".join(r2["errors"]))
        exp_no_stage = {k: v for k, v in exp.items() if k != "research_stage"}
        r3 = dt.validate_proposal(exp_no_stage, stage="confirmation")
        self.assertFalse(r3["ok"])
        self.assertTrue(any("representation" in e for e in r3["errors"]))
        # Mechanism development needs mechanism + probe.
        dev = {"id": "DEV-001", "research_stage": "mechanism_development",
               "focal_question": "Does complementary mechanism B resolve A's limitation?",
               "mechanism": "Combine A and B with shared calibration.",
               "next_probe": "Ablate A, B, and A+B on matched roots."}
        self.assertTrue(dt.validate_proposal(dev, stage="mechanism_development")["ok"])
        dev_bad = {k: v for k, v in dev.items() if k != "next_probe"}
        self.assertFalse(dt.validate_proposal(dev_bad, stage="mechanism_development")["ok"])
        # Confirmation-only fields cannot bypass strict confirmation via stage label.
        bypass = dict(exp_no_stage, seed_block={"start": 1, "end": 2},
                      confirmatory_claim=True)
        rb = dt.validate_proposal(bypass, stage="exploration")
        self.assertFalse(rb["ok"])
        self.assertTrue(any("stage misclassification" in e for e in rb["errors"]))
        # CLI honors --stage.
        with tempfile.TemporaryDirectory() as td:
            pf = Path(td) / "exp.json"
            pf.write_text(json.dumps(exp_no_stage), encoding="utf-8")
            cmd = [sys.executable, str(TOOLS / "discovery_tools.py"), "validate-proposal",
                   "--file", str(pf), "--stage", "exploration"]
            cp = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            self.assertEqual(cp.returncode, 0, cp.stderr + cp.stdout)
            self.assertTrue(json.loads(cp.stdout)["ok"])


class ExactMathTests(unittest.TestCase):
    def test_bayes_exact_and_sequential(self):
        payload = {
            "prior": {"A": "0.5", "B": "0.5"},
            "likelihood": {
                "A": {"obs1": "0.8", "obs2": "0.2"},
                "B": {"obs1": "0.3", "obs2": "0.7"},
            },
            "observation": "obs1",
        }
        out = dt.bayes_update(payload)
        self.assertEqual(out["exact_posterior_fractions"], {"A": "8/11", "B": "3/11"})
        self.assertAlmostEqual(out["posterior"]["A"]["float"], 8 / 11, places=12)

        seq = dict(payload, observations=["obs1", "obs2"])
        out_seq = dt.bayes_update(seq)
        # Direct unnormalised: A: .5*.8*.2=.08, B: .5*.3*.7=.105 -> 16/37 and 21/37
        self.assertEqual(out_seq["exact_posterior_fractions"], {"A": "16/37", "B": "21/37"})

    def test_bayes_rejects_bad_probability(self):
        with self.assertRaises(dt.ToolError):
            dt.bayes_update({
                "prior": {"A": "0.5", "B": "-0.1"},
                "likelihood": {"A": {"o": "1"}, "B": {"o": "1"}},
                "observation": "o",
            })
        with self.assertRaises(dt.ToolError):
            dt.bayes_update({
                "prior": {"A": "0.5", "B": "0.2"},
                "likelihood": {"A": {"o": "1"}, "B": {"o": "1"}},
                "observation": "o",
            })

    def test_expected_value_and_cvar_boundary(self):
        payload = {
            "actions": [
                {"name": "safe", "states": [{"state": "all", "prob": 1, "payoff": 10}]},
                {"name": "risky", "states": [
                    {"state": "win", "prob": "0.5", "payoff": "20"},
                    {"state": "lose", "prob": "0.5", "payoff": "0"},
                ]},
            ],
            "cvar_alpha": "0.5",
        }
        out = dt.expected_values(payload)
        by = {a["name"]: a for a in out["actions"]}
        self.assertEqual(by["safe"]["expected_value"]["exact"], "10")
        self.assertEqual(by["risky"]["expected_value"]["exact"], "10")
        self.assertEqual(by["safe"]["lower_cvar"]["exact"], "10")
        self.assertEqual(by["risky"]["lower_cvar"]["exact"], "0")
        self.assertEqual(out["best_by_expected_value"], "safe")  # ties resolve first
        self.assertEqual(out["best_by_lower_cvar"], "safe")
        self.assertTrue(out["risk_sensitive_differs"] is False)

        boundary = dt.lower_cvar([
            {"prob": Fraction(1, 2), "payoff": Fraction(0)},
            {"prob": Fraction(1, 2), "payoff": Fraction(10)},
        ], Fraction(3, 4))
        self.assertEqual(boundary, Fraction(10, 3))

    def test_evsi_exact_zero_noisy_and_positive_informative(self):
        base = {
            "states": [{"name": "s0", "prior": "0.5"}, {"name": "s1", "prior": "0.5"}],
            "actions": [
                {"name": "a0", "payoff": {"s0": "1", "s1": "0"}},
                {"name": "a1", "payoff": {"s0": "0", "s1": "1"}},
            ],
        }
        uninformative = dict(base, signals=[
            {"name": "z0", "likelihood": {"s0": "0.5", "s1": "0.5"}},
            {"name": "z1", "likelihood": {"s0": "0.5", "s1": "0.5"}},
        ])
        out0 = dt.value_of_information(uninformative)
        self.assertEqual(out0["expected_value_of_sample_information"]["exact"], "0")

        perfect = dict(base, signals=[
            {"name": "z0", "likelihood": {"s0": "1", "s1": "0"}},
            {"name": "z1", "likelihood": {"s0": "0", "s1": "1"}},
        ])
        out1 = dt.value_of_information(perfect)
        self.assertEqual(out1["expected_payoff_without_information"]["exact"], "1/2")
        self.assertEqual(out1["expected_payoff_with_information"]["exact"], "1")
        self.assertEqual(out1["expected_value_of_sample_information"]["exact"], "1/2")
        post = {row["signal"]: row["posterior"] for row in out1["signals"]}
        self.assertEqual(post["z0"]["s0"]["exact"], "1")

    def test_evsi_rejects_invalid_signal_channel(self):
        payload = {
            "states": [{"name": "s0", "prior": "1"}],
            "actions": [{"name": "a", "payoff": {"s0": "1"}}],
            "signals": [{"name": "z", "likelihood": {"s0": "0.9"}}],
        }
        with self.assertRaises(dt.ToolError):
            dt.value_of_information(payload)


class TransferSearchAndCliTests(unittest.TestCase):
    def test_transfer_search_ranking_and_missing_library(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "lib.jsonl"
            p.write_text(
                json.dumps({"id": "T1", "title": "Ranking and selection", "readme": "common random numbers"}) + "\n" +
                json.dumps({"id": "T2", "title": "Belief inference", "readme": "Bayesian posterior"}) + "\n" +
                "{broken\n",
                encoding="utf-8",
            )
            out = dt.search_library(p, "common random ranking", limit=1)
            self.assertEqual(out["total_records"], 2)
            self.assertEqual(out["results"][0]["id"], "T1")
            self.assertTrue(out["results"][0]["_parse_issues"])
            missing = dt.search_library(Path(td) / "nope.jsonl", "x")
            self.assertEqual(missing["results"], [])

    def test_cli_bayes_and_validation_exit_codes(self):
        payload = {
            "prior": {"A": 0.5, "B": 0.5},
            "likelihood": {"A": {"x": 1, "y": 0}, "B": {"x": 0, "y": 1}},
            "observation": "x",
        }
        with tempfile.TemporaryDirectory() as td:
            pf = Path(td) / "bayes.json"
            pf.write_text(json.dumps(payload), encoding="utf-8")
            r = subprocess.run([sys.executable, str(TOOLS / "discovery_tools.py"), "bayes", "--file", str(pf)],
                               capture_output=True, text=True, timeout=20)
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            self.assertEqual(out["exact_posterior_fractions"], {"A": "1", "B": "0"})
            bad = Path(td) / "bad_prop.json"
            bad.write_text("{}", encoding="utf-8")
            r2 = subprocess.run([sys.executable, str(TOOLS / "discovery_tools.py"), "validate-proposal", "--file", str(bad)],
                                capture_output=True, text=True, timeout=20)
            self.assertEqual(r2.returncode, 1)
            self.assertFalse(json.loads(r2.stdout)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
