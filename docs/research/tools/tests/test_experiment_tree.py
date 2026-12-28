#!/usr/bin/env python3
"""Isolated tests for the branching experiment tree bookkeeping tool."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))
import experiment_tree as et  # noqa: E402


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = et.main(argv)
    return rc, out.getvalue(), err.getvalue()


class ExperimentTreeTests(unittest.TestCase):
    def test_init_add_branch_update_summary_frontier(self):
        root = Path(tempfile.mkdtemp(prefix="mitsake-experiment-tree-test-"))
        path = root / "docs" / "research" / "orchestration" / "experiment_tree.json"
        rc, out, err = run_cli(["--path", str(path), "init", "--json"])
        self.assertEqual(rc, 0, err)
        self.assertTrue(json.loads(out)["ok"])

        rc, out, err = run_cli([
            "--path", str(path), "add", "--parent", "ROOT", "--id", "E01",
            "--area", "early_midgame_eval", "--title", "Rack-board residual",
            "--hypothesis", "board fit predicts next-turn value",
            "--gate", "fresh 40-cluster Macondo gate", "--json",
        ])
        self.assertEqual(rc, 0, err)
        rc, out, err = run_cli([
            "--path", str(path), "add", "--parent", "E01", "--id", "E02",
            "--area", "early_midgame_eval", "--title", "Board-change variant",
            "--status", "proposed", "--json",
        ])
        self.assertEqual(rc, 0, err)
        rc, out, err = run_cli([
            "--path", str(path), "update", "--id", "E01", "--status", "fail",
            "--summary", "delta MP -0.05, gate failed",
            "--artifact", "docs/research/discovery/E01.json", "--json",
        ])
        self.assertEqual(rc, 0, err)

        rc, out, err = run_cli(["--path", str(path), "validate", "--json"])
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["issues"], [])

        rc, out, _ = run_cli(["--path", str(path), "summary", "--json"])
        self.assertEqual(rc, 0)
        summary = json.loads(out)
        self.assertEqual(summary["experiment_count"], 2)
        self.assertEqual(summary["by_status"]["fail"], 1)
        self.assertEqual(summary["by_status"]["proposed"], 1)
        self.assertEqual(summary["by_area"]["early_midgame_eval"]["total"], 2)
        self.assertEqual(summary["open_experiments"], ["E02"])

        rc, out, _ = run_cli(["--path", str(path), "frontier", "--json"])
        self.assertEqual(rc, 0)
        frontier = json.loads(out)["nodes"]
        self.assertEqual([n["id"] for n in frontier], ["E02"])
        self.assertEqual(frontier[0]["parent"], "E01")

        rc, out, _ = run_cli(["--path", str(path), "tree"])
        self.assertEqual(rc, 0)
        self.assertIn("[fail] E01", out)
        self.assertIn("[proposed] E02", out)

    def test_audit_node_and_priority_counts(self):
        root = Path(tempfile.mkdtemp(prefix="mitsake-experiment-tree-test-"))
        path = root / "docs" / "research" / "orchestration" / "experiment_tree.json"
        run_cli(["--path", str(path), "init", "--json"])
        rc, _, err = run_cli([
            "--path", str(path), "add", "--parent", "ROOT", "--id", "V01",
            "--kind", "audit", "--area", "eval_infrastructure",
            "--title", "Replay integrity audit", "--status", "excluded", "--json",
        ])
        self.assertEqual(rc, 0, err)
        rc, out, _ = run_cli(["--path", str(path), "summary", "--json"])
        self.assertEqual(rc, 0)
        d = json.loads(out)
        self.assertEqual(d["experiment_count"], 0)
        self.assertEqual(d["audit_count"], 1)
        self.assertEqual(d["by_status"]["excluded"], 0)

    def test_next_claim_enforces_single_active_and_exhaustion(self):
        root = Path(tempfile.mkdtemp(prefix="mitsake-experiment-tree-test-"))
        path = root / "docs" / "research" / "orchestration" / "experiment_tree.json"
        run_cli(["--path", str(path), "init", "--json"])
        run_cli(["--path", str(path), "add", "--parent", "ROOT", "--id", "E01",
                 "--area", "early_midgame_eval", "--title", "first", "--json"])
        run_cli(["--path", str(path), "add", "--parent", "ROOT", "--id", "E02",
                 "--area", "early_midgame_eval", "--title", "second", "--json"])
        # Preview does not mutate.
        rc, out, _ = run_cli(["--path", str(path), "next", "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["state"], "proposed")
        tree = et.load_tree(path)
        self.assertEqual(tree["nodes"]["E01"]["status"], "proposed")
        # Claim marks first node running.
        rc, out, _ = run_cli(["--path", str(path), "next", "--claim", "--json"])
        self.assertEqual(rc, 0)
        d = json.loads(out)
        self.assertEqual(d["state"], "claimed")
        self.assertEqual(d["node"]["id"], "E01")
        # Calling again returns the existing running node, not E02.
        rc, out, _ = run_cli(["--path", str(path), "next", "--claim", "--json"])
        self.assertEqual(rc, 0)
        d = json.loads(out)
        self.assertEqual(d["state"], "running")
        self.assertEqual(d["node"]["id"], "E01")
        # Finish E01, claim E02, finish E02, then exhaustion.
        run_cli(["--path", str(path), "update", "--id", "E01", "--status", "fail",
                 "--summary", "closed", "--json"])
        rc, out, _ = run_cli(["--path", str(path), "next", "--claim", "--json"])
        self.assertEqual(json.loads(out)["node"]["id"], "E02")
        run_cli(["--path", str(path), "update", "--id", "E02", "--status", "success",
                 "--summary", "done", "--json"])
        rc, out, _ = run_cli(["--path", str(path), "next", "--claim", "--json"])
        self.assertEqual(rc, 0)
        d = json.loads(out)
        self.assertTrue(d["exhausted"])
        self.assertIsNone(d["node"])

    def test_validation_catches_bad_parent_cycle_and_duplicate_add(self):
        root = Path(tempfile.mkdtemp(prefix="mitsake-experiment-tree-test-"))
        path = root / "docs" / "research" / "orchestration" / "experiment_tree.json"
        run_cli(["--path", str(path), "init", "--json"])
        tree = et.load_tree(path)
        with self.assertRaises(ValueError):
            et.add_node(tree, node_id="E01", parent="MISSING", title="x",
                        area="early_midgame_eval")
        et.add_node(tree, node_id="E01", parent="ROOT", title="x",
                    area="early_midgame_eval")
        with self.assertRaises(ValueError):
            et.add_node(tree, node_id="E01", parent="ROOT", title="duplicate",
                        area="early_midgame_eval")
        # Corrupt parent pointer manually: validation must catch the mismatch/cycle.
        tree["nodes"]["ROOT"]["parent"] = "E01"
        issues = et.validate_tree(tree)
        self.assertTrue(any("root parent must be null" in i for i in issues))
        self.assertTrue(any("cycle" in i for i in issues))


if __name__ == "__main__":
    unittest.main(verbosity=2)
