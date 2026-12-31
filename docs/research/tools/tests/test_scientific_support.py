#!/usr/bin/env python3
"""Known-answer and adversarial-fixture tests for scientific_support.py."""
from __future__ import annotations

import contextlib
import io
import json
import math
import os
import shutil
import sqlite3
import statistics
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))

import scientific_support as ss  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path: Path, obj) -> None:
    write(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def make_fixture() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-support-test-"))
    docs = root / "docs" / "research"
    vault = root / "ai-vault-scrabble" / "AI_Vault"
    exp = vault / "experiments"
    for d in (docs / "foundation", docs / "reliability" / "records", exp):
        d.mkdir(parents=True, exist_ok=True)
    # Registry (includes one registry-only row and one confirmation relationship).
    write(vault / "EXPERIMENT_REGISTRY.md",
          "# Experiment registry\n\n"
          "| ID | Hypothesis | Sample | Result | Record |\n"
          "| --- | --- | --- | --- | --- |\n"
          "| M9001 | Paired screen mechanism vs baseline | 4 clusters, 8 games per arm | **SCREEN GATE PASSED**; advance to M9002 confirmation | `experiments/M9001_results.md` |\n"
          "| M9002 | Independent confirmation of M9001 paired screen | 4 clusters, 8 games per arm | **CONFIRMATION GATE FAILED**; M9001 screen did not replicate | `experiments/M9002_results.md` |\n"
          "| M9007 | Registry-only accepted mechanism | 2 synthetic fixtures | ACCEPTED and adopted; no strength claim | `experiments/M9007_results.md` |\n")
    # Structured records.
    recs = [
        {
            "experiment": "M9001", "date": "2026-12-20",
            "hypothesis": "Paired sampling candidate improves paired match points",
            "mechanism": "Common-rack paired trial sampling candidate pool mechanism",
            "code_revision": "abc1234", "config": "4 fresh clusters (8 games per arm), NWL23, Macondo Zig v1.0.8, 4 workers",
            "seeds": "900001-900004 CONSUMED", "primary_metric": "paired cluster match points",
            "metrics": {"wdl_control": "2-0-2", "wdl_candidate": "3-0-1", "delta_mp": 0.125,
                        "mp_ci95": [-0.1, 0.35], "delta_spread": 4.5, "spread_ci95": [-2.0, 11.0],
                        "game_total_search_ms_control": 100.0, "game_total_search_ms_candidate": 120.0},
            "outcome": "screen gate passed (delta MP +0.125>=+0.02); both audits passed; no adoption/default change; advance to M9002 confirmation",
            "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9001_results.md; M9001_summary.json; audits",
            "next_action": "Run independent fresh-seed confirmation M9002", "uncertainty": "synthetic fixture uncertainty",
        },
        {
            "experiment": "M9002", "date": "2026-12-21",
            "hypothesis": "Independent confirmation of common-rack paired trial sampling",
            "mechanism": "Same M9001 paired trial sampling candidate",
            "code_revision": "abc1234", "config": "4 fresh clusters (8 games per arm), NWL23, Macondo Zig v1.0.8",
            "seeds": "900011-900014 CONSUMED", "primary_metric": "paired cluster match points",
            "metrics": {"wdl_control": "2-0-2", "wdl_candidate": "1-0-3", "delta_mp": -0.025,
                        "mp_ci95": [-0.1, 0.05], "delta_spread": -2.0, "spread_ci95": [-8.0, 4.0]},
            "outcome": "confirmation gate failed (delta MP -0.025, CI crosses zero); M9001 screen did not replicate; no default change",
            "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9002_results.md",
            "next_action": "Close paired route on these seeds", "uncertainty": "synthetic fixture uncertainty",
        },
        {
            "experiment": "M9003", "date": "2026-12-22",
            "hypothesis": "Development diagnostic of candidate allocation changes actions",
            "mechanism": "Local root candidate allocation diagnostic",
            "code_revision": "def5678", "config": "4 fresh local roots, proxy terminal worlds",
            "seeds": "no official seeds", "primary_metric": "paired terminal proxy MP delta per root",
            "metrics": {"roots": 4, "action_changes": 1, "mp_delta_mean": -0.0125, "mp_ci95": [-0.08, 0.055],
                        "spread_delta_mean": -1.0, "spread_ci95": [-4.0, 2.0]},
            "outcome": "development gate failed: 1/4 roots changed; MP -0.0125 CI crosses zero; clock passed; route closed",
            "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9003_development_diagnostic.json",
            "next_action": "Close diagnostic route", "uncertainty": "root cluster bootstrap synthetic",
        },
        {
            "experiment": "M9004", "date": "2026-12-23",
            "hypothesis": "Accepted historical mechanism candidate", "mechanism": "Historical static utility improvement",
            "code_revision": "old1234", "config": "historical baseline", "outcome": "ACCEPTED and adopted; no strength claim",
            "artifact": "ai-vault-scrabble/AI_Vault/experiments/M9004_closeout.md", "next_action": "monitor",
        },
    ]
    write(docs / "EXPERIMENTS.jsonl", "\n".join(json.dumps(r) for r in recs) + "\n")
    # Panel summaries with unit-level clusters.
    clusters1 = [{"seed": i, "delta_mp": v, "delta_spread": v * 2}
                 for i, v in enumerate([0.5, 0.0, 0.5, -0.5])]
    clusters2 = [{"seed": 10 + i, "delta_mp": v, "delta_spread": v * 2}
                 for i, v in enumerate([-0.5, 0.0, 0.5, -0.1])]
    write_json(exp / "M9001_summary.json", {
        "experiment": "M9001", "clusters": clusters1, "games_per_arm": 8,
        "paired_delta_mp": 0.125, "paired_delta_mp_ci95": [-0.1, 0.35],
        "paired_delta_spread": 4.5, "paired_delta_spread_ci95": [-2.0, 11.0],
        "control_wdl": "2-0-2", "candidate_wdl": "3-0-1", "advance_screen": True,
    })
    write_json(exp / "M9002_summary.json", {
        "experiment": "M9002", "clusters": clusters2, "games_per_arm": 8,
        "paired_delta_mp": -0.025, "paired_delta_mp_ci95": [-0.1, 0.05],
        "paired_delta_spread": -2.0, "paired_delta_spread_ci95": [-8.0, 4.0],
        "control_wdl": "2-0-2", "candidate_wdl": "1-0-3", "confirmation_gate_passed": False,
    })
    write(exp / "M9001_results.md", "# M9001 results\n\nBoth audits passed. Control W-D-L 2-0-2; candidate W-D-L 3-0-1.\n")
    write(exp / "M9002_results.md", "# M9002 results\n\nConfirmation gate failed; clock audit passed.\n")
    write(exp / "M9001_closeout.md", "# M9001 closeout\n\nScreen passed; confirmation required; no adoption.\n")
    write(exp / "M9002_closeout.md", "# M9002 closeout\n\nConfirmation failed; M9001 screen did not replicate.\n")
    write(exp / "M9004_closeout.md", "# M9004 closeout\n\nACCEPTED and adopted. Historical evidence only.\n")
    write_json(exp / "M9003_development_diagnostic.json", {
        "experiment": "M9003", "roots": 4, "paired_worlds": 8, "action_changes": 1,
        "clock_gate_passed": True, "mp_delta_mean": -0.0125, "mp_delta_ci95": [-0.08, 0.055],
        "spread_delta_mean": -1.0, "spread_delta_ci95": [-4.0, 2.0],
        "rows": [{"index": 0, "mp_delta": -0.1}, {"index": 1, "mp_delta": 0.0},
                 {"index": 2, "mp_delta": 0.05}, {"index": 3, "mp_delta": 0.0}],
    })
    write(exp / "M9003_closeout.md", "# M9003 closeout\n\nDevelopment diagnostic closed; no official seeds.\n")
    write(exp / "M9003_postmortem.md", "# M9003 postmortem\n\nDescriptive decision-loss case; not causal.\n")
    # Text-only recent closeout (tests text regex fallback).
    write(exp / "M9008_closeout.md",
          "# M9008 closeout — text-only screen\n\nBoth audits passed. Control W-D-L 2-0-2; candidate W-D-L 3-0-1. "
          "Paired candidate-minus-control match points 0.05 (95% cluster CI [-0.05, 0.15]); "
          "mean spread delta 4.5 ([-2.0, 11.0]). Clock gate passed. Screen gate passed; confirmation required.\n")
    # Incomplete artifact-only ID.
    write(exp / "M9005_preregistration.md", "# M9005 preregistration\n\nPending only; no results.\n")
    # Directory-held primary evidence.
    write(exp / "M9006" / "disposition.md", "# M9006 disposition\n\nDiagnostic complete; no strength inference.\n")
    write_json(exp / "M9006" / "results.json", {"experiment": "M9006", "status": "diagnostic_complete"})
    write_json(exp / "M9006" / "freeze.json", {"schema": "fixture-freeze"})
    # Reliability record -> verification presence.
    write_json(docs / "reliability" / "records" / "M9001_verification.json",
               {"experiment_id": "M9001", "claims": [{"text": "fixture"}]})
    # Foundation register and identity snapshot.
    write_json(docs / "foundation" / "REMEDIATION_REGISTER.json", {
        "schema": "fixture", "status_vocabulary": ["RESOLVED_VERIFIED"],
        "production_release_blockers": [], "active_experiment_restrictions": [],
        "reconciliation": {"completion_claimed": True, "reconciled_on": "2026-12-27", "summary": "fixture closure"},
        "items": [
            {"id": "FOUND-INFO-01", "title": "Public info canonical order", "requirement": "Equivalent public states deterministic",
             "source_evidence": "M9001 fixture", "affected_subsystem": "game.py agents.py", "production_reachability": "production",
             "severity": "critical", "status": "RESOLVED_VERIFIED"},
            {"id": "FOUND-EXACT-04", "title": "Exact search failure propagation", "requirement": "No silent skip",
             "source_evidence": "fixture", "affected_subsystem": "endgame.rs", "production_reachability": "production",
             "severity": "critical", "status": "RESOLVED_VERIFIED"},
        ],
        "lifted_experiment_restrictions": [
            {"restriction": "Canonical public-information ordering caveat", "affected_experiments": ["M9001"],
             "removal_condition": "FOUND-INFO-01 verified"},
        ],
    })
    write_json(docs / "foundation" / "PRODUCTION_IDENTITIES.json", {
        "schema": "fixture-identities", "generated_at": "2026-12-27T00:00:00Z",
        "identities": {
            "historical_validated_champion": {
                "id": "fixture-champion", "role": "historical_validated_champion",
                "status": "historical_reference", "description": "M9004-era fixture champion; no superiority claim",
                "source_revision": "old1234",
                "evidence": ["ai-vault-scrabble/AI_Vault/experiments/M9004_closeout.md"],
            }
        },
    })
    return root


class ScientificSupportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = make_fixture()
        cls.support = cls.root / "docs" / "research" / "support"
        cls.meta = ss.build_support(cls.root, cls.support, include_resources=False)
        cls.census = {json.loads(l)["id"]: json.loads(l)
                      for l in (cls.support / "data" / "census.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
        cls.matrix = {json.loads(l)["id"]: json.loads(l)
                      for l in (cls.support / "data" / "evidence_matrix.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
        cls.power = [json.loads(l) for l in (cls.support / "data" / "statistical_power.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        cls.pairs = [json.loads(l) for l in (cls.support / "data" / "proxy_transfer.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        cls.cards = [json.loads(l) for l in (cls.support / "data" / "pivotal_cards.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, ignore_errors=True)

    def test_census_covers_files_directories_registry_and_incomplete(self):
        for eid in ("M9001", "M9002", "M9003", "M9004", "M9005", "M9006", "M9007", "M9008"):
            self.assertIn(eid, self.census)
        self.assertTrue(self.census["M9001"]["has_summary"])
        self.assertTrue(self.census["M9001"]["has_results"])
        self.assertTrue(self.census["M9006"]["has_closeout"] or self.census["M9006"]["has_results"])
        self.assertIn("data_directory", self.census["M9006"]["role_counts"])
        self.assertFalse(self.census["M9005"]["usable_evidence"])
        self.assertTrue(self.census["M9005"]["missing_primary_document"])
        self.assertTrue(self.census["M9007"]["has_registry_record"])

    def test_matrix_known_answers_and_missing_preservation(self):
        m1 = self.matrix["M9001"]
        self.assertAlmostEqual(m1["match_point_effect"], 0.125)
        self.assertEqual(m1["match_point_ci95"], [-0.1, 0.35])
        self.assertAlmostEqual(m1["spread_effect"], 4.5)
        self.assertEqual(m1["independent_units"], {"unit": "clusters", "n": 4, "games_per_arm": 8})
        self.assertEqual(m1["historical_verdict"], "screen_passed_pending_confirmation")
        self.assertEqual(m1["screen_outcome"], "passed_recorded")
        self.assertIn("reliability_record_present", m1["verification_status"])
        self.assertEqual(m1["foundation_status"], "conditionally_interpretable_known_restriction_history")
        self.assertEqual(m1["reconsideration"]["historical_closure_scope"], "not_a_failure_closure")

        m2 = self.matrix["M9002"]
        self.assertAlmostEqual(m2["match_point_effect"], -0.025)
        self.assertEqual(m2["historical_verdict"], "confirmation_failed")
        self.assertEqual(m2["retrospective_classification"], "proxy_transfer_failure")
        self.assertEqual(m2["confirmation_outcome"], "failed_recorded")
        self.assertEqual(m2["clock_compliance"]["status"], "passed")
        self.assertEqual(m2["reconsideration"]["historical_closure_scope"], "candidate_or_cohort_on_tested_conditions")
        self.assertFalse(m2["reconsideration"]["mechanism_exhausted"])
        self.assertTrue(m2["reconsideration"]["requires_recorded_material_difference"])
        # Reconsideration CLI must preserve historical result and show material-difference options.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ss.main(["reconsider", "M9002", "--root", str(self.root),
                          "--support-dir", str(self.support), "--json"])
        self.assertEqual(rc, 0)
        rej = json.loads(buf.getvalue())
        self.assertEqual(rej["historical_verdict"], "confirmation_failed")
        self.assertFalse(rej["mechanism_exhausted"])
        self.assertTrue(rej["reconsideration_requirements"]["reconsideration_allowed_with"])

        m3 = self.matrix["M9003"]
        self.assertAlmostEqual(m3["match_point_effect"], -0.0125)
        self.assertEqual(m3["independent_units"]["n"], 4)
        self.assertEqual(m3["action_change_frequency"], {"changed": 1, "total": 4, "rate": 0.25})
        self.assertEqual(m3["clock_compliance"]["status"], "passed")
        self.assertIn("clock_gate_passed=true", m3["clock_compliance"]["basis"])

        m8 = self.matrix["M9008"]
        self.assertAlmostEqual(m8["match_point_effect"], 0.05)
        self.assertEqual(m8["match_point_ci95"], [-0.05, 0.15])
        self.assertAlmostEqual(m8["spread_effect"], 4.5)
        self.assertEqual(m8["match_point_effect"] is not None, True)

        m5 = self.matrix["M9005"]
        self.assertIsNone(m5["match_point_effect"])
        self.assertIn("match_point_effect", m5["missing_fields"])
        self.assertIsNone(m5["hypothesis"])

        m4 = self.matrix["M9004"]
        self.assertEqual(m4["historical_verdict"], "accepted_or_adopted_recorded")
        self.assertEqual(m4["retrospective_classification"], "historical_acceptance_adoption_recorded")

    def test_power_recalculated_from_independent_clusters(self):
        p1 = next(p for p in self.power if p["id"] == "M9001")
        vals = [0.5, 0.0, 0.5, -0.5]
        self.assertEqual(p1["n"], 4)
        self.assertAlmostEqual(p1["mean"], statistics.fmean(vals))
        self.assertAlmostEqual(p1["sd"], statistics.stdev(vals))
        self.assertAlmostEqual(p1["se"], statistics.stdev(vals) / math.sqrt(4))
        self.assertAlmostEqual(p1["mde80_normal_approx"], (1.959963984540054 + 0.8416212335729143) * p1["se"])
        self.assertEqual(p1["stored_effect"], 0.125)
        self.assertAlmostEqual(p1["stored_mean_abs_diff"], 0.0, places=12)
        self.assertIn("0.02", p1["n_required_80pct_approx"])
        p3 = next(p for p in self.power if p["id"] == "M9003")
        self.assertEqual(p3["metric"], "mp_delta_per_root")
        self.assertAlmostEqual(p3["mean"], statistics.fmean([-0.1, 0.0, 0.05, 0.0]))

    def test_transfer_pair_and_contradiction_are_traceable(self):
        pair = next(p for p in self.pairs if p["screen_id"] == "M9001" and p["confirmation_id"] == "M9002")
        self.assertEqual(pair["confidence"], "high")
        self.assertFalse(pair["directional_agreement"])
        self.assertAlmostEqual(pair["effect_change_confirm_minus_screen"], -0.15)
        summary = json.loads((self.support / "data" / "proxy_transfer_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["numeric_both_pairs"], 1)
        self.assertEqual(summary["directional_agreement_n"], 0)
        self.assertNotIn("false_negative_rate", summary)
        self.assertTrue(any("false-negative" in c for c in summary["cautions"]))

    def test_contamination_triage_is_conservative(self):
        doc = json.loads((self.support / "data" / "foundation_contamination.json").read_text(encoding="utf-8"))
        self.assertTrue(doc["completion_claimed"])
        self.assertEqual([x["id"] for x in doc["known_explicit_restriction_history"]], ["M9001"])
        self.assertIn("M9001", next(i for i in doc["items"] if i["id"] == "FOUND-INFO-01")["matrix_ids_with_surface_overlap"])
        self.assertTrue(any("not invalidated" in c.lower() for c in doc["cautions"]))

    def test_cards_briefing_and_bounded_retrieval(self):
        ids = [c["id"] for c in self.cards]
        self.assertIn("M9001", ids)
        self.assertIn("M9002", ids)
        self.assertTrue(any(c["competing_interpretations"] for c in self.cards))
        self.assertTrue(all(c["evidence_refs"] for c in self.cards))
        briefing = (self.support / "CURRENT_BRIEFING.md").read_text(encoding="utf-8")
        for token in ("Current verified production", "Proxy-transfer evidence", "Bounded retrieval",
                      "M9001", "M9002", "false-negative rate", "Resource"):
            self.assertIn(token, briefing)
        # CLI bounded card/artifact/family output.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ss.main(["card", "M9008", "--root", str(self.root), "--support-dir", str(self.support), "--max-chars", "900"])
        self.assertEqual(rc, 0)
        self.assertLessEqual(len(buf.getvalue()), 950)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ss.main(["artifact", "M9001", "--role", "results_md", "--excerpt", "120",
                          "--root", str(self.root), "--support-dir", str(self.support), "--json"])
        self.assertEqual(rc, 0)
        art = json.loads(buf.getvalue())
        self.assertLessEqual(len(art["content"]), 120)
        self.assertTrue(art["path"].startswith("ai-vault-scrabble/"))

    def test_verification_clean_and_detects_injected_failures(self):
        rep = ss.verify_support(self.root, self.support)
        self.assertTrue(rep["ok"], rep["findings"])
        # Copy to a fresh root to inject defects without touching the clean build.
        bad_root = Path(tempfile.mkdtemp(prefix="mitsake-support-bad-"))
        try:
            shutil.copytree(self.root, bad_root / "repo")
            r2 = bad_root / "repo"
            s2 = r2 / "docs" / "research" / "support"
            mat_path = s2 / "data" / "evidence_matrix.jsonl"
            rows = [json.loads(l) for l in mat_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            for row in rows:
                if row["id"] == "M9001":
                    row["match_point_effect"] = 0.5          # contradicts structured record
                    row["match_point_ci95"] = [0.4, 0.1]     # invalid CI order
                    row["evidence_refs"].append("ai-vault-scrabble/AI_Vault/experiments/DOES_NOT_EXIST.md")
                    row["independent_units"]["n"] = 0        # invalid unit count
            mat_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            p_path = s2 / "data" / "statistical_power.jsonl"
            prows = [json.loads(l) for l in p_path.read_text(encoding="utf-8").splitlines() if l.strip()]
            for prow in prows:
                if prow["id"] == "M9001":
                    prow["stored_effect"] = 0.99             # power mean mismatch
            p_path.write_text("\n".join(json.dumps(r) for r in prows) + "\n", encoding="utf-8")
            rep_bad = ss.verify_support(r2, s2)
            kinds = {f["check"] for f in rep_bad["findings"]}
            self.assertFalse(rep_bad["ok"])
            for expected in ("missing_evidence_ref", "invalid_ci_order_or_shape",
                             "invalid_independent_unit_count", "power_mean_mismatch",
                             "record_vs_matrix_effect_mismatch"):
                self.assertIn(expected, kinds)
        finally:
            shutil.rmtree(bad_root, ignore_errors=True)

    def test_allowance_audit_reads_local_telemetry_without_inventing_billing(self):
        d = Path(tempfile.mkdtemp(prefix="mitsake-allowance-test-"))
        try:
            db = d / "opencode.db"
            con = sqlite3.connect(db)
            con.executescript("""
                CREATE TABLE session_v2(id TEXT PRIMARY KEY, title TEXT, model TEXT,
                    tokens_input INTEGER, tokens_output INTEGER, tokens_reasoning INTEGER,
                    tokens_cache_read INTEGER, tokens_cache_write INTEGER,
                    time_created INTEGER, time_updated INTEGER);
                CREATE TABLE session_message(id TEXT PRIMARY KEY, session_id TEXT, type TEXT,
                    seq INTEGER, time_created INTEGER, time_updated INTEGER, data TEXT);
                CREATE TABLE session_part(message_id TEXT, session_id TEXT, ordinal INTEGER,
                    type TEXT, call_id TEXT, time_created INTEGER, time_updated INTEGER, data TEXT);
            """)
            sid = "ses_synthetic"
            now_ms = int(time.time() * 1000)
            con.execute("INSERT INTO session_v2 VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (sid, "Synthetic", json.dumps({"id": "m", "providerID": "p"}),
                         1000, 200, 150, 5000, 10, now_ms - 1000, now_ms))
            con.execute("INSERT INTO session_message VALUES(?,?,?,?,?,?,?)",
                        ("msg_1", sid, "assistant", 1, now_ms - 500, now_ms, json.dumps({
                            "tokens": {"input": 1000, "output": 200, "reasoning": 150, "cache": {"read": 5000}}
                        })))
            con.execute("INSERT INTO session_message VALUES(?,?,?,?,?,?,?)",
                        ("msg_c", sid, "compaction", 2, now_ms - 400, now_ms, "{}"))
            con.execute("INSERT INTO session_part VALUES(?,?,?,?,?,?,?,?)",
                        ("msg_1", sid, 0, "tool", "c1", now_ms - 500, now_ms,
                         json.dumps({"tool": "shell", "output": "x" * 80})))
            con.commit(); con.close()
            ctx = {"timestamp": "2026-01-01T00:00:00Z", "session_id": sid,
                   "context": {"measured": 100, "limit": 1000, "compaction_count": 1, "compacted": True},
                   "cache": {"session": {"input": 10, "cache_read": 90, "cache_write": 0, "hit_weighted_pct": 90.0}},
                   "allowance": {"go": {"rolling": {"percent": 3, "limited": False, "resets_in_hours": 2.0}}},
                   "allowance_projection": {"rolling": {"rate_pct_per_hour": 1.0, "window_hours": 1.0}},
                   "unavailable": ["per-request allowance not exposed"]}
            audit = ss.collect_allowance_audit(self.root, db_path=str(db), current_session=sid, context_json=ctx)
            s = audit["sessions"][sid]
            self.assertEqual(s["session_v2_cumulative"]["output_tokens"], 200)
            self.assertEqual(s["assistant_token_rollups"]["24h"]["uncached_input_tokens"], 1000)
            self.assertEqual(s["assistant_token_rollups"]["24h"]["reasoning_tokens"], 150)
            self.assertEqual(s["tool_call_counts"], {"shell": 1})
            self.assertEqual(s["compaction_events_count"], 1)
            self.assertEqual(audit["provider_allowance_snapshot"]["allowance"]["go"]["rolling"]["percent"], 3)
            self.assertIn("Per-request/provider allowance charge in tokens or currency", audit["measured_vs_unavailable"]["unavailable"])
            mp, jp = ss.write_allowance_report(self.root, self.support, audit)
            self.assertTrue(mp.is_file() and jp.is_file())
            report = mp.read_text(encoding="utf-8")
            self.assertIn("measured", report.lower())
            self.assertIn("not provider formulas", report.lower())
            self.assertIn("billing formula is inferred", report.lower())
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_request_next_claim_lifecycle(self):
        base = {"required_operation": "retrieve", "scope": "fixture",
                "acceptance_criteria": "bounded result", "priority": "normal"}
        ss.create_request(self.root, dict(base, request_id="REQ-NEXT-NORMAL",
                                          scientific_question="Normal fixture question"))
        ss.create_request(self.root, dict(base, request_id="REQ-NEXT-HIGH", priority="high",
                                          scientific_question="High fixture question"))
        chosen = ss.next_request(self.root, claim=True)
        self.assertIsNotNone(chosen)
        self.assertEqual(chosen["request_id"], "REQ-NEXT-HIGH")
        self.assertEqual(chosen["status"], "running")
        nxt = ss.next_request(self.root)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt["request_id"], "REQ-NEXT-NORMAL")
        self.assertEqual(nxt["status"], "pending")

    def test_handoff_request_idempotency_and_response_schema(self):
        spec = {
            "request_id": "REQ-TEST-001", "scientific_question": "Fixture question",
            "required_operation": "retrieve evidence", "scope": "M9001/M9002",
            "acceptance_criteria": "traceable references", "priority": "high",
        }
        a = ss.create_request(self.root, spec)
        self.assertTrue(a["created"])
        b = ss.create_request(self.root, spec)
        self.assertFalse(b["created"])
        self.assertTrue(b["idempotent_existing"])
        req_id = "REQ-TEST-001"
        updated = ss.update_request(self.root, req_id, {
            "status": "completed", "result_summary": "Fixture result",
            "uncertainty": "Synthetic", "verification_status": "structural checks only",
            "evidence_references": ["M9001", "M9002"],
        })
        self.assertEqual(updated["status"], "completed")
        self.assertEqual(updated["response"]["result_summary"], "Fixture result")
        self.assertEqual(len(list((ss.handoff_dir(self.root)).glob("REQ-TEST-001*.json"))), 1)
        with self.assertRaises(ValueError):
            ss.create_request(self.root, {"request_id": "REQ-BAD"})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ss.main(["request-show", "REQ-TEST-001", "--root", str(self.root)])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(buf.getvalue())["request_id"], req_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
