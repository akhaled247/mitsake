#!/usr/bin/env python3
"""Behavioral tests for the autonomy-first harness support CLI (isolated fixtures)."""
from __future__ import annotations

import contextlib
import io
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

import harness_support as hs  # noqa: E402
import reliability_gate as rg  # noqa: E402


def make_fixture() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-harness-support-test-"))
    (root / "docs" / "plan").mkdir(parents=True)
    (root / "docs" / "research" / "reliability" / "records").mkdir(parents=True)
    (root / "docs" / "research" / "support" / "handoff" / "requests").mkdir(parents=True)
    (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
        "# Benchmark seed registry\n\n"
        "| seed | n | end | status | description |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| 20300001 | 20 | 20300020 | CONSUMED | M9000 main: previous fixture |\n"
        "| 111910001 | 20 | 111910020 | RETIRED | M1119 exploratory historical high block |\n"
        "Forbidden example: `20300010`–`20300012`.\n",
        encoding="utf-8",
    )
    (root / "artifact.json").write_text('{"fixture": true}\n', encoding="utf-8")
    return root


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = hs.main(argv)
    return rc, out.getvalue(), err.getvalue()


class HarnessSupportTests(unittest.TestCase):
    def setUp(self):
        self.root = make_fixture()

    def test_capture_exploration_auto_fills_provenance_and_validates(self):
        rc, out, err = run_cli([
            "--root", str(self.root), "capture", "--stage", "exploration",
            "--id", "EXPL-9001", "--question", "Does a different representation help?",
            "--investigation", "Isolated fixture probe; timing deliberately irrelevant.",
            "--observations", "Observed a signal on the fixture.", "--uncertainty", "Fixture only.",
            "--artifact", "artifact.json", "--next-step", "Probe a different representation.",
            "--out", "docs/research/reliability/records/EXPL-9001.json", "--json",
        ])
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertTrue(res["ok"])
        rec = json.loads((self.root / "docs/research/reliability/records/EXPL-9001.json").read_text(encoding="utf-8"))
        self.assertEqual(rec["research_stage"], "exploration")
        self.assertTrue(rec["provenance"]["revision"])
        self.assertTrue(rec["provenance"]["environment"]["python"])
        self.assertEqual(rec["provenance"]["artifact_metadata"][0]["sha256"],
                         hs.sha256_file(self.root / "artifact.json"))
        errs, _ = rg.check_record_data(rec)
        self.assertEqual(errs, [])

    def test_capture_development_material_difference_and_bypass_rejected(self):
        rc, out, err = run_cli([
            "--root", str(self.root), "capture", "--stage", "mechanism_development",
            "--id", "DEV-9001", "--hypothesis", "Combined mechanisms resolve each limitation.",
            "--mechanism", "Conditional activation of A with B.", "--assumption", "Failures were limited.",
            "--investigation", "Matched fixture ablation.", "--observations", "Interaction observed.",
            "--uncertainty", "Fixture only.", "--artifact", "artifact.json",
            "--prior", "M9000", "--material-differences", "Different representation/complement.",
            "--next-step", "Optimize activation.", "--out", "dev.json", "--json", "--dry-run",
        ])
        self.assertEqual(rc, 0, err)
        self.assertTrue(json.loads(out)["dry_run"])
        self.assertFalse((self.root / "dev.json").exists())

        extra = self.root / "extra.json"
        extra.write_text(json.dumps({"seed_block": {"start": 20300021, "end": 20300025}}), encoding="utf-8")
        rc2, _, err2 = run_cli([
            "--root", str(self.root), "capture", "--stage", "exploration", "--id", "EXPL-9002",
            "--question", "q", "--investigation", "i", "--observations", "o", "--uncertainty", "u",
            "--artifact", "artifact.json", "--extra-file", str(extra), "--out", "bad.json",
        ])
        self.assertEqual(rc2, 2)
        self.assertIn("stage misclassification", err2)
        self.assertFalse((self.root / "bad.json").exists())

    def test_snapshot_captures_git_environment_and_artifact_hash(self):
        snap = hs.snapshot(self.root, ["artifact.json", "missing.txt"])
        self.assertEqual(snap["schema"], "mitsake-provenance-snapshot/v1")
        self.assertIn("python", snap["environment"])
        self.assertTrue(snap["artifacts"][0]["exists"])
        self.assertEqual(snap["artifacts"][0]["sha256"], hs.sha256_file(self.root / "artifact.json"))
        self.assertFalse(snap["artifacts"][1]["exists"])

    def test_seed_reserve_transition_lifecycle_and_rejections(self):
        self.assertEqual(hs.next_free_seed(self.root), 20300021)
        res = hs.seed_reserve(self.root, "M9001", 5, "fixture confirmation block")
        self.assertEqual((res["start"], res["end"], res["status"]), (20300021, 20300025, "RESERVED_NOT_INVOKED"))
        self.assertIn("RESERVED_NOT_INVOKED", (self.root / hs.SEED_LEDGER_REL).read_text(encoding="utf-8"))

        with self.assertRaises(ValueError):
            hs.seed_reserve(self.root, "M9002", 2, "overlap", start=20300020)
        with self.assertRaises(ValueError):
            hs.seed_reserve(self.root, "EXPL-9001", 1, "exploration cannot reserve official seeds")

        with self.assertRaises(ValueError):
            hs.seed_transition(self.root, "M9001", 20300021, "CONSUMED", evidence="artifact.json")
        out = hs.seed_transition(self.root, "M9001", 20300021, "INVOKED_RETIRED")
        self.assertEqual(out["from"], "RESERVED_NOT_INVOKED")
        with self.assertRaises(ValueError):
            hs.seed_transition(self.root, "M9001", 20300021, "CONSUMED")
        out2 = hs.seed_transition(self.root, "M9001", 20300021, "CONSUMED", evidence="artifact.json")
        self.assertEqual(out2["to"], "CONSUMED")
        with self.assertRaises(ValueError):
            hs.seed_transition(self.root, "M9001", 20300021, "CONSUMED", evidence="artifact.json")

        rows = [r for r in hs.ledger_rows(self.root) if r["experiment"] == "M9001"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "CONSUMED")
        # Existing historical row remains intact.
        old = [r for r in hs.ledger_rows(self.root) if r["experiment"] == "M9000"]
        self.assertEqual(old[0]["status"], "CONSUMED")

    def test_seed_cli_dry_run_does_not_mutate_and_invalid_returns_nonzero(self):
        before = (self.root / hs.SEED_LEDGER_REL).read_text(encoding="utf-8")
        rc, out, _ = run_cli([
            "--root", str(self.root), "seed-reserve", "--experiment", "M9001", "--count", "2",
            "--description", "dry run", "--dry-run", "--json",
        ])
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["start"], 20300021)
        self.assertEqual((self.root / hs.SEED_LEDGER_REL).read_text(encoding="utf-8"), before)
        rc2, _, err2 = run_cli([
            "--root", str(self.root), "seed-transition", "--experiment", "M9001",
            "--start", "20300021", "--to", "INVOKED_RETIRED",
        ])
        self.assertEqual(rc2, 2)
        self.assertIn("expected exactly one", err2)

    def test_real_manifest_verifies_and_capability_filter_works(self):
        res = hs.verify_capabilities(ROOT)
        self.assertTrue(res["ok"], res["errors"])
        self.assertGreaterEqual(res["operations"], 15)
        rows = hs.parse_capabilities(ROOT)
        self.assertTrue(any("seed-reserve" in r["invoke"] for r in rows))
        rc, out, err = run_cli(["--root", str(ROOT), "capabilities", "--query", "seed-reserve", "--json"])
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        self.assertTrue(any("seed-reserve" in r["invoke"] for r in data["operations"]))

    def test_changes_brief_and_changed_symbols_git_fixture(self):
        root = Path(tempfile.mkdtemp(prefix="mitsake-changes-test-"))
        (root / "mitsake" / "scrabble_engine").mkdir(parents=True)
        f = root / "mitsake" / "scrabble_engine" / "sample.py"
        f.write_text("def alpha():\n    return 1\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.email=t@e.invalid", "-c", "user.name=T",
                        "commit", "-q", "-m", "init"], check=True)
        f.write_text("def alpha():\n    return 2\n\ndef beta():\n    return alpha()\n", encoding="utf-8")
        rc, out, err = run_cli(["--root", str(root), "changes", "--limit", "3", "--symbols", "--json"])
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        self.assertEqual(data["git"]["dirty"], True)
        self.assertTrue(any(c["subject"] == "init" for c in data["commits"]))
        self.assertTrue(any(x["path"].endswith("sample.py") for x in data["changed_files"]))
        names = [s["name"] for row in data.get("changed_symbols", []) for s in row.get("symbols", [])]
        self.assertIn("beta", names)

    def test_artifact_index_auto_refreshes_and_is_queryable(self):
        root = make_fixture()
        d = root / "docs" / "research" / "discovery"
        d.mkdir(parents=True, exist_ok=True)
        (d / "ANYTIME_EXAMPLE.md").write_text("one\n", encoding="utf-8")
        res = hs.query_artifacts(root, query="anytime", limit=5)
        self.assertEqual(res["matched"], 1)
        self.assertEqual(res["artifacts"][0]["path"], "docs/research/discovery/ANYTIME_EXAMPLE.md")
        self.assertTrue((root / hs.ARTIFACT_CACHE_REL).is_file())
        (d / "M9999_results.md").write_text("new\n", encoding="utf-8")
        res2 = hs.query_artifacts(root, query="M9999", limit=5)
        self.assertEqual(res2["matched"], 1)
        self.assertEqual(res2["artifacts"][0]["id"], "M9999")
        cache = json.loads((root / hs.ARTIFACT_CACHE_REL).read_text(encoding="utf-8"))
        self.assertGreaterEqual(cache["count"], 2)

    def test_codex_usage_extracts_compact_latest_record(self):
        root = make_fixture()
        rollout = root / "rollout-fixture.jsonl"
        rows = [
            {"timestamp": "2026-12-27T19:00:00Z", "type": "event_msg", "payload": {"type": "token_count",
             "info": {"model_context_window": 1000, "last_token_usage": {"input_tokens": 10, "output_tokens": 2, "total_tokens": 12},
                      "total_token_usage": {"input_tokens": 10, "output_tokens": 2, "total_tokens": 12}},
             "rate_limits": {"primary": {"used_percent": 10.0, "window_minutes": 300, "resets_at": 123},
                             "secondary": {"used_percent": 20.0, "window_minutes": 10080, "resets_at": 456},
                             "limit_id": "codex", "plan_type": "plus"}}},
            {"timestamp": "2026-12-27T19:01:00Z", "type": "token_usage_record",
             "payload": {"model": "gpt-test", "usage": {"input_tokens": 20, "output_tokens": 4, "total_tokens": 24},
                         "thread_token_usage": {"input_tokens": 100, "output_tokens": 20, "total_tokens": 120}}},
        ]
        rollout.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        data = hs.codex_usage(rollout)
        self.assertEqual(data["model"], "gpt-test")
        self.assertEqual(data["last_token_usage"]["total_tokens"], 12)
        self.assertEqual(data["rate_limits"]["primary"]["used_percent"], 10.0)
        text = hs.format_usage(data)
        self.assertIn("Thread total", text)
        self.assertLess(len(text), 1200)

    def test_brief_is_compact_and_contains_orientation_fields(self):
        rc, out, err = run_cli(["--root", str(ROOT), "brief", "--json"])
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        for key in ("git", "seed", "work", "latest_experiments", "read_next", "support_manifest"):
            self.assertIn(key, data)
        self.assertEqual(data["support_manifest"], "docs/research/SUPPORT_MANIFEST.md")
        text = hs.format_brief(data)
        self.assertLess(len(text), 3000)
        self.assertIn("Next unused official seed", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
