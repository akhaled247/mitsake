#!/usr/bin/env python3
"""Known-answer tests for research_evidence.py on isolated fixtures."""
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

import research_evidence as re_tool  # noqa: E402


def make_fixture() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-evidence-test-"))
    (root / "docs" / "research" / "persistence").mkdir(parents=True)
    (root / "docs" / "research" / "reliability" / "records").mkdir(parents=True)
    (root / "docs" / "research" / "reliability" / "matrices").mkdir(parents=True)
    (root / "docs" / "research" / "discovery").mkdir(parents=True)
    (root / "docs" / "plan").mkdir(parents=True)
    vault = root / "ai-vault-scrabble" / "AI_Vault"
    (vault / "experiments").mkdir(parents=True)
    (root / "mitsake" / "scripts").mkdir(parents=True)

    recs = [
        {"experiment": "M9001", "date": "2026-01-01", "hypothesis": "paired sampling improves match points",
         "mechanism": "common-rack paired trial sampling", "config": "20 clusters", "outcome": "screen gate passed; advance to confirmation",
         "metrics": {"delta_mp": 0.1}, "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9001_results.md",
         "next_action": "independent confirmation"},
        {"experiment": "M9002", "date": "2026-01-02", "hypothesis": "depth-2 search improves match points",
         "mechanism": "full depth-2 6x4 spread search", "config": "20 clusters", "outcome": "screen gate failed; no advance",
         "metrics": {"delta_mp": -0.05}, "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9002_results.md",
         "next_action": "do not retune depth-2 route"},
        {"experiment": "M9003", "date": "2026-01-03", "hypothesis": "accepted baseline improvement",
         "mechanism": "extra feature", "config": "20 clusters", "outcome": "accepted and adopted",
         "metrics": {"delta_mp": 0.2}, "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9003_results.md",
         "next_action": "monitor"},
    ]
    (root / "docs" / "research" / "EXPERIMENTS.jsonl").write_text(
        "\n".join(json.dumps(r) for r in recs) + "\n{broken}\n", encoding="utf-8")
    (vault / "experiments" / "M9002_results.md").write_text(
        "# M9002 results\n\nCLOSED / SCREEN GATE FAILED / NO ADVANCE. Depth-2 route closed.\n", encoding="utf-8")
    (vault / "experiments" / "M9001_results.md").write_text(
        "# M9001 results\n\nSCREEN PASSED; confirmation required. paired sampling.\n", encoding="utf-8")
    (vault / "experiments" / "M9003_results.md").write_text(
        "# M9003 results\n\nACCEPTED and adopted.\n", encoding="utf-8")
    (vault / "RESEARCH_LOG.md").write_text(
        "2026-01-02 / test | M9002 CLOSED / SCREEN GATE FAILED / NO ADVANCE: depth-2 route closed. Evidence M9002_results.md.\n",
        encoding="utf-8")
    (vault / "AGENT_CURRENT.md").write_text(
        "M9002 CLOSED / no advance; next select a different family.\n", encoding="utf-8")
    (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
        "| seed | n | end | status | description |\n| --- | --- | --- | --- | --- |\n"
        "| 900001 | 20 | 900020 | CONSUMED | M9002 main: depth-2 screen vs Macondo |\n"
        "| 900021 | 1 | 900021 | INVOKED_RETIRED | M9002 smoke: audit only |\n",
        encoding="utf-8")
    (root / "docs" / "research" / "reliability" / "records" / "M9002_verification.json").write_text(
        json.dumps({"experiment_id": "M9002", "hypothesis": "depth-2", "risk_tier": 2,
                    "claims": [{"text": "screen failed"}]}), encoding="utf-8")
    (root / "docs" / "research" / "discovery" / "transfer_library.jsonl").write_text(
        json.dumps({"id": "T01", "title": "Ranking and selection", "status": "closed_on_existing_cohorts",
                    "evaluated_in": ["M9002"], "scrabble_analog": "depth-2 related allocation"}) + "\n",
        encoding="utf-8")
    (root / "mitsake" / "scripts" / "m9002_panel_tools.py").write_text("# stub\n", encoding="utf-8")
    (root / "docs" / "research" / "persistence" / "EXECUTION_STATE.json").write_text(
        json.dumps({"state": "WAITING_FOR_COMPUTATION", "reason": "running_local_jobs_1",
                    "inbox_pending": 0, "updated_at": "2026-01-03T00:00:00Z",
                    "jobs": [{"id": "sh_1", "status": "running", "title": "ex043_macondo_panel M9002"}]}),
        encoding="utf-8")
    progress = vault / "experiments" / "M9002_main_control_progress.jsonl"
    progress.write_text(
        json.dumps({"record_type": "panel_start", "games": 2}) + "\n" +
        json.dumps({"record_type": "game_complete", "game_index": 0}) + "\n", encoding="utf-8")
    return root


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = make_fixture()
        cls.index = cls.root / "docs" / "research" / "tools" / "index" / "test.sqlite"
        cls.meta = re_tool.build_index(cls.root, cls.index)
        cls.con = re_tool.connect(cls.index)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_build_counts_and_parse_issue_preserved(self):
        self.assertEqual(self.meta["seed_rows"], 2)
        self.assertGreaterEqual(self.meta["docs"], 10)
        self.assertTrue(any("EXPERIMENTS.jsonl" in x for x in self.meta["parse_issues"]))
        self.assertTrue(self.index.is_file())

    def test_search_with_filters_and_provenance(self):
        res = re_tool.search_docs(self.con, "paired sampling", limit=5, kind="experiment")
        self.assertTrue(res)
        self.assertEqual(res[0]["experiment_id"], "M9001")
        self.assertIn("EXPERIMENTS.jsonl", res[0]["path"])
        self.assertEqual(res[0]["status"], "pending_validation")
        res2 = re_tool.search_docs(self.con, "depth-2", limit=10, experiment="M9002")
        self.assertTrue(any(r["kind"] == "results" for r in res2))
        self.assertTrue(any(r["kind"] == "verification_record" for r in res2))
        self.assertTrue(any(r["kind"] == "seed_row" for r in res2))

    def test_related_evidence_card(self):
        card = re_tool.related_evidence(self.con, "M-9002", limit=5)
        self.assertTrue(card["ok"])
        self.assertEqual(card["experiment_id"], "M9002")
        self.assertEqual(card["outcome_class"], "no_advance")
        self.assertTrue(any("M9002_results.md" in a for a in card["artifacts"]))
        self.assertEqual(len(card["seeds"]), 2)
        self.assertTrue(card["reliability"])
        self.assertEqual(card["transfer"][0]["id"], "T01")
        self.assertTrue(any(r["id"] == "M9001" for r in card["related_experiments"]))
        self.assertTrue(card["warnings"])
        self.assertIn("candidate/cohort closed", card["warnings"][0])
        self.assertEqual(card["reconsideration"]["scope"], "candidate_or_cohort_on_tested_conditions")
        self.assertFalse(card["reconsideration"]["mechanism_exhausted"])
        self.assertIn("not mechanism exhaustion", re_tool.format_related(card))
        missing = re_tool.related_evidence(self.con, "M9999")
        self.assertFalse(missing["ok"])

    def test_closed_excludes_accepted_and_returns_closed(self):
        rows = re_tool.closed_evidence(self.con, "depth-2", limit=5)
        ids = [r["id"] for r in rows]
        self.assertIn("M9002", ids)
        self.assertNotIn("M9003", ids)
        self.assertEqual(rows[0]["outcome_class"], "no_advance")
        self.assertEqual(rows[0]["closure_scope"], "candidate_or_cohort_on_tested_conditions")
        self.assertIn("reconsideration_note", rows[0])

    def test_ledger_filters_and_rounding(self):
        rows = re_tool.ledger_rows(self.con, experiment="M9002", seed=None, status=None)
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["status"] for r in rows}, {"CONSUMED", "INVOKED_RETIRED"})
        one = re_tool.ledger_rows(self.con, experiment=None, seed=900021, status=None)
        self.assertEqual(len(one), 1)
        self.assertEqual(one[0]["experiment_id"], "M9002")
        none = re_tool.ledger_rows(self.con, experiment="M9003", seed=None, status=None)
        self.assertEqual(none, [])

    def test_status_progress_and_timing_advice(self):
        st = re_tool.progress_status(self.root)
        self.assertTrue(st["ok"])
        self.assertEqual(st["running_jobs"], 1)
        self.assertTrue(st["timing_sensitive_active"])
        self.assertEqual(len(st["recent_arms"]), 1)
        arm = st["recent_arms"][0]
        self.assertEqual(arm["completed_games"], 1)
        self.assertEqual(arm["expected_games"], 2)
        self.assertFalse(arm["complete"])
        self.assertIn("timing-sensitive", st["advisory"])

    def test_ensure_db_auto_refreshes_when_sources_change(self):
        root = make_fixture()
        index = root / "docs" / "research" / "tools" / "index" / "auto.sqlite"
        re_tool.ensure_db(root, index)
        self.assertFalse(re_tool.ensure_db(root, index))
        with (root / "docs" / "research" / "EXPERIMENTS.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"experiment": "M9004", "date": "2026-01-04",
                                "hypothesis": "fresh artifact keyword alpha",
                                "mechanism": "new mechanism", "outcome": "diagnostic"}) + "\n")
        (root / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M9004_results.md").write_text(
            "# M9004 results\n\nFresh refresh marker zeta.\n", encoding="utf-8")
        self.assertTrue(re_tool.ensure_db(root, index))
        con = re_tool.connect(index)
        try:
            rows = re_tool.search_docs(con, "refresh marker zeta", limit=5)
            self.assertTrue(any(r.get("experiment_id") == "M9004" for r in rows), rows)
        finally:
            con.close()

    def test_cli_search_and_ledger_json(self):
        base = [sys.executable, str(TOOLS / "research_evidence.py")]
        common = ["--root", str(self.root), "--index", str(self.index)]
        r = subprocess.run(base + ["search", "depth-2", "--experiment", "M9002", "--limit", "3", "--json"] + common,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = json.loads(r.stdout)
        self.assertTrue(rows)
        self.assertTrue(all(x["experiment_id"] == "M9002" for x in rows))
        r2 = subprocess.run(base + ["ledger", "--seed", "900005", "--json"] + common,
                            capture_output=True, text=True, timeout=30)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(len(json.loads(r2.stdout)), 1)
        r3 = subprocess.run(base + ["related", "M9999", "--json"] + common,
                            capture_output=True, text=True, timeout=30)
        self.assertEqual(r3.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
