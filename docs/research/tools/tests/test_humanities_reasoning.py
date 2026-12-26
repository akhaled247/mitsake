#!/usr/bin/env python3
"""Tests for humanities_reasoning.py deterministic helpers."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))

import humanities_reasoning as hr  # noqa: E402


def valid_case():
    return {
        "case_id": "CASE-1",
        "source": {"citation": "Fatsis 2024 report", "identifier": "https://example.org/report",
                   "source_type": "secondary"},
        "observable_facts": ["Player chose an 11-letter bridge placement scoring 92 points."],
        "evidence_status": "anecdote",
        "decision_or_behavior": "Chose a bridge/hook word through existing anchors.",
        "consequence": "Scored more than three alternative bingo options reported.",
        "similarities": ["Multiple board anchors and rack letters interact."],
        "material_differences": ["Human lexicon recall differs from exhaustive computational move generation."],
        "analogy_limits": ["Single highlighted play is not a representative behavior sample."],
        "competing_explanations": ["Spatial template recognition", "Chance search among memorized words"],
        "transfer_hypothesis": "Candidate ranking may omit rare high-value bridge placements.",
        "falsification_test": {"change": "Audit candidate-pool support against exhaustive legal moves",
                               "metric": "omission rate of reference-high-value moves",
                               "criterion": ">=5% omission on 20 frozen roots", "budget": "30 CPU-minutes, no seeds"},
        "confidence_limits": "Single public report; no raw game record or timing data analysed here.",
    }


def valid_argument():
    return {
        "claim": "Raising trial count uniformly should improve strength because seed instability is high.",
        "premises": ["M1464 found 7/36 roots changed action across seeds.", "Clock idle fraction was high."],
        "implicit_premises": ["The reference high-trial action is closer to optimal than the 4-trial action."],
        "evidence": [
            {"claim": "M1464 seed instability", "source": "M1464_postmortem.md", "status": "diagnostic"},
            {"claim": "M1465 6x16 screen failed", "source": "M1465_results.md", "status": "empirical"},
        ],
        "alternative_explanations": ["Utility model bias dominates variance", "Screen noise/winner's curse"],
        "assumptions": ["Rollout estimator is unbiased enough that variance reduction helps."],
        "scope_limitations": ["Public root cohort; fixed opponent/lexicon."],
        "qualifier": "Provisional; only if allocation/variance mechanism is separated from bias and cost.",
        "rebuttal_conditions": ["Fresh screen shows no decision-quality gain at equal work."],
        "conclusion_strength": "provisional",
    }


class CaseAndArgumentTests(unittest.TestCase):
    def test_case_valid_and_failures(self):
        self.assertTrue(hr.check_case(valid_case())["ok"])
        bad = valid_case(); bad["competing_explanations"] = ["only one"]
        r = hr.check_case(bad); self.assertFalse(r["ok"])
        self.assertTrue(any("competing_explanations" in e for e in r["errors"]))
        bad = valid_case(); bad["source"]["source_type"] = "anecdote"; bad["evidence_status"] = "established"
        r = hr.check_case(bad); self.assertFalse(r["ok"])
        self.assertTrue(any("anecdotal source" in e for e in r["errors"]))
        bad = valid_case(); bad["observable_facts"] = ["He believed the position was winning."]
        r = hr.check_case(bad); self.assertTrue(any("mental states" in w for w in r["warnings"]))

    def test_argument_valid_and_failures(self):
        self.assertTrue(hr.check_argument(valid_argument())["ok"])
        bad = valid_argument(); bad["alternative_explanations"] = ["one"]
        self.assertFalse(hr.check_argument(bad)["ok"])
        bad = valid_argument(); bad["conclusion_strength"] = "established"
        r = hr.check_argument(bad)
        self.assertFalse(r["ok"])
        self.assertTrue(any("replicated" in e for e in r["errors"]))


class AchTests(unittest.TestCase):
    def test_known_matrix_ranking_diagnostic_and_unknown(self):
        obj = {
            "hypotheses": [{"id": "H1", "description": "real gain"}, {"id": "H2", "description": "noise"},
                           {"id": "H3", "description": "alternative mechanism"}],
            "evidence": [
                {"id": "E1", "weight": 1, "ratings": {"H1": "inconsistent", "H2": "consistent", "H3": "consistent"}},
                {"id": "E2", "weight": 2, "ratings": {"H1": "consistent", "H2": "inconsistent", "H3": "unknown"}},
                {"id": "E3", "weight": 1, "ratings": {"H1": "neutral", "H2": "neutral", "H3": "neutral"}},
            ],
        }
        out = hr.ach_summary(obj)
        self.assertEqual(out["ranked_by_fewest_inconsistencies"], ["H3", "H1", "H2"])
        self.assertEqual(out["scores"]["H1"]["inconsistent"], 1)
        self.assertEqual(out["scores"]["H2"]["weighted_inconsistency"], 2.0)
        self.assertEqual(out["scores"]["H3"]["inconsistent"], 0)
        self.assertEqual(out["scores"]["H3"]["unknown"], 1)
        self.assertEqual(out["diagnostic_evidence"], ["E1", "E2"])
        self.assertEqual(out["non_diagnostic_evidence"], ["E3"])

    def test_ach_validation(self):
        base = {
            "hypotheses": ["H1", "H2"],
            "evidence": [{"id": "E1", "ratings": {"H1": "consistent", "H2": "inconsistent"}}],
        }
        self.assertEqual(hr.ach_summary(base)["ranked_by_fewest_inconsistencies"][0], "H1")
        bad = json.loads(json.dumps(base)); bad["evidence"][0]["ratings"]["H1"] = "maybe"
        with self.assertRaises(ValueError):
            hr.ach_summary(bad)
        bad = json.loads(json.dumps(base)); bad["evidence"][0]["ratings"].pop("H2")
        with self.assertRaises(ValueError):
            hr.ach_summary(bad)
        bad = json.loads(json.dumps(base)); bad["hypotheses"] = ["H1"]
        with self.assertRaises(ValueError):
            hr.ach_summary(bad)

    def test_cli_ach_and_check_argument(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "ach.json"
            p.write_text(json.dumps({
                "hypotheses": ["H1", "H2"],
                "evidence": [{"id": "E1", "ratings": {"H1": "consistent", "H2": "inconsistent"}}],
            }), encoding="utf-8")
            r = subprocess.run([sys.executable, str(TOOLS / "humanities_reasoning.py"), "ach", "--file", str(p), "--json"],
                               capture_output=True, text=True, timeout=20)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["ranked_by_fewest_inconsistencies"][0], "H1")
            bad = Path(td) / "bad.json"; bad.write_text("{}", encoding="utf-8")
            r2 = subprocess.run([sys.executable, str(TOOLS / "humanities_reasoning.py"), "check-argument", "--file", str(bad)],
                                capture_output=True, text=True, timeout=20)
            self.assertEqual(r2.returncode, 1)
            good = Path(td) / "arg.json"; good.write_text(json.dumps(valid_argument()), encoding="utf-8")
            r3 = subprocess.run([sys.executable, str(TOOLS / "humanities_reasoning.py"), "check-argument", "--file", str(good)],
                                capture_output=True, text=True, timeout=20)
            self.assertEqual(r3.returncode, 0, r3.stdout + r3.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
