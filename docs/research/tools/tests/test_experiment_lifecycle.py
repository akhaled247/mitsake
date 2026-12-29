#!/usr/bin/env python3
"""Isolated tests for the deterministic experiment lifecycle tools."""
from __future__ import annotations

import contextlib
import io
import json
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))

import experiment_lifecycle as el  # noqa: E402
import experiment_tree as et  # noqa: E402
import harness_check as hc  # noqa: E402
import token_ledger as tl  # noqa: E402


def make_root() -> Path:
    return Path(tempfile.mkdtemp(prefix="mitsake-lifecycle-test-"))


def seed_tree(root: Path, nodes: list[tuple[str, str]]) -> Path:
    tree = et.default_tree()
    for nid, status in nodes:
        et.add_node(tree, node_id=nid, parent="ROOT", title=f"Test {nid}",
                    area="early_midgame_eval", hypothesis="H", gate="G",
                    status=status)
    p = root / el.TREE_REL
    et.save_tree(p, tree)
    return p


def write_plan(root: Path, node: str, stages: list[dict], **extra) -> Path:
    obj = {"schema": el.PLAN_SCHEMA, "node": node, "stages": stages,
           "timeout_seconds": 10, **extra}
    p = root / f"{node}_plan.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj), encoding="utf-8")
    return p


def run_cli(argv: list[str], root: Path) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = el.main(["--root", str(root), *argv])
    return rc, out.getvalue(), err.getvalue()


class LifecycleTests(unittest.TestCase):
    def test_brief_prepare_seeds_and_prereg(self):
        root = make_root()
        seed_tree(root, [("A01", "proposed")])
        disc = root / "docs" / "research" / "discovery"
        disc.mkdir(parents=True, exist_ok=True)
        (disc / "used.txt").write_text("seed 1650000000 used", encoding="utf-8")
        tool = root / "tool.py"
        tool.write_text("print('hi')\n", encoding="utf-8")
        plan = write_plan(root, "A01", [
            {"name": "tier1", "tier": 1, "argv": [sys.executable, "-c", "print('ok')"]},
        ], files=["tool.py"], gates=["spread > 0"], seed_count=12)
        rc, out, err = run_cli(["brief", "--node", "A01", "--json"], root)
        self.assertEqual(rc, 0, err)
        brief = json.loads(out)
        self.assertEqual(brief["node"]["id"], "A01")
        self.assertEqual(brief["node"]["hypothesis"], "H")
        rc, out, err = run_cli(["brief", "--node", "A01", "--prompt"], root)
        self.assertEqual(rc, 0, err)
        self.assertIn("fresh Mitsake experiment session", out)
        self.assertIn("complete_node.py", out)
        rc, out, err = run_cli(["prepare", "--node", "A01", "--plan", str(plan), "--json"], root)
        self.assertEqual(rc, 0, err)
        prep = json.loads(out)
        self.assertTrue(prep["ok"])
        self.assertEqual(prep["seeds"]["count"], 12)
        self.assertNotEqual(prep["seeds"]["base"], 1650000000)
        prereg = root / prep["prereg"]
        self.assertIn("Test A01".split()[1], prereg.read_text(encoding="utf-8"))
        manifest = json.loads((root / prep["run_dir"] / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["seeds"]["count"], 12)
        self.assertIn("tool.py", manifest["file_hashes"])
        # Second prepare without --force must refuse.
        rc, _, err = run_cli(["prepare", "--node", "A01", "--plan", str(plan)], root)
        self.assertNotEqual(rc, 0)
        self.assertIn("already exists", err)
        # Requested overlapping seed base must be rejected.
        rc, _, err = run_cli(["prepare", "--node", "A01", "--plan", str(plan),
                              "--seed-base", "1650000000", "--seed-count", "5", "--force"], root)
        self.assertNotEqual(rc, 0)
        self.assertIn("overlaps", err)

    def test_run_foreground_status_and_wait(self):
        root = make_root()
        seed_tree(root, [("A02", "running")])
        out_file = root / "ran.txt"
        plan = write_plan(root, "A02", [
            {"name": "tier0", "tier": 0, "argv": [sys.executable, "-c",
             f"from pathlib import Path; Path(r'{out_file}').write_text('t0')"]},
            {"name": "tier1", "tier": 1, "argv": [sys.executable, "-c",
             f"from pathlib import Path; Path(r'{out_file}').write_text('t1')"]},
        ])
        rc, out, err = run_cli(["prepare", "--node", "A02", "--plan", str(plan), "--json"], root)
        self.assertEqual(rc, 0, err)
        rc, out, err = run_cli(["run", "--node", "A02", "--tier", "1", "--json"], root)
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertEqual(res["status"], "completed")
        self.assertEqual(res["stages"], ["tier1"])
        self.assertEqual(out_file.read_text(encoding="utf-8"), "t1")
        rc, out, err = run_cli(["status", "--node", "A02", "--json"], root)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["status"], "completed")
        rc, out, err = run_cli(["wait", "--node", "A02", "--timeout", "2", "--json"], root)
        self.assertEqual(rc, 0, err)
        completion = json.loads(out)["completion"]
        self.assertEqual(completion["status"], "completed")

    def test_run_background_returns_launch_then_wait(self):
        root = make_root()
        seed_tree(root, [("A03", "running")])
        plan = write_plan(root, "A03", [
            {"name": "bg", "tier": 1, "argv": [sys.executable, "-c", "print('bg ok')"]},
        ])
        run_cli(["prepare", "--node", "A03", "--plan", str(plan), "--json"], root)
        rc, out, err = run_cli(["run", "--node", "A03", "--background", "--json"], root)
        self.assertEqual(rc, 0, err)
        launch = json.loads(out)
        self.assertEqual(launch["mode"], "background")
        self.assertIn("run_id", launch)
        rc, out, err = run_cli(["wait", "--node", "A03", "--timeout", "15", "--json"], root)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["status"], "completed")

    def test_run_timeout_fails_compact(self):
        root = make_root()
        seed_tree(root, [("A04", "running")])
        plan = write_plan(root, "A04", [
            {"name": "slow", "tier": 0, "argv": [sys.executable, "-c", "import time; time.sleep(5)"],
             "timeout_seconds": 0.25},
        ])
        run_cli(["prepare", "--node", "A04", "--plan", str(plan), "--json"], root)
        rc, out, err = run_cli(["run", "--node", "A04", "--json"], root)
        self.assertNotEqual(rc, 0)
        res = json.loads(out)
        self.assertEqual(res["status"], "timeout")

    def test_complete_maps_status_and_renders_without_commit(self):
        root = make_root()
        seed_tree(root, [("A05", "running"), ("A06", "running"), ("A07", "running")])
        disc = root / "docs" / "research" / "discovery"
        disc.mkdir(parents=True, exist_ok=True)
        art = disc / "A05_EVIDENCE.json"
        art.write_text('{"ok": true}', encoding="utf-8")
        verdict = root / "verdict_A05.json"
        verdict.write_text(json.dumps({
            "node": "A05", "decision": "prune_tier1_futility", "tier": 1,
            "summary": "CI upper below +2.0 MEME", "artifacts": ["docs/research/discovery/A05_EVIDENCE.json"],
            "metrics": {"delta_spread": 0.1, "ci95": [-1.0, 1.5]},
            "checks": {"clock": "clean"},
        }), encoding="utf-8")
        rc, out, err = run_cli(["complete", "--node", "A05", "--verdict", str(verdict),
                                "--no-commit", "--json"], root)
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertEqual(res["tree_status"], "fail")
        self.assertEqual(res["tier"], 1)
        self.assertEqual(res["status_label"], "fail @ T1")
        self.assertIn("FAILED - Tier 1", res["summary"])
        tree = json.loads((root / el.TREE_REL).read_text(encoding="utf-8"))
        node = tree["nodes"]["A05"]
        self.assertEqual(node["status"], "fail")
        self.assertEqual(node["tier"], 1)
        self.assertIn("docs/research/discovery/A05_RESULT_", " ".join(node["artifacts"]))
        self.assertTrue((root / res["result"]).is_file())
        closeout = (root / res["closeout"]).read_text(encoding="utf-8")
        self.assertIn("delta_spread", closeout)
        self.assertIn("fail @ T1", closeout)
        # Tier 1 cannot be marked success.
        v_bad = root / "verdict_bad.json"
        v_bad.write_text(json.dumps({"node": "A06", "decision": "success", "tier": 1,
                                     "summary": "should reject"}), encoding="utf-8")
        rc, _, err = run_cli(["complete", "--node", "A06", "--verdict", str(v_bad),
                              "--no-commit"], root)
        self.assertNotEqual(rc, 0)
        self.assertIn("Tier 1 cannot mark success", err)
        # Promotion keeps node running and does not claim success.
        v_prom = root / "verdict_prom.json"
        v_prom.write_text(json.dumps({"node": "A07", "decision": "promote_tier2", "tier": 1,
                                      "summary": "Tier 1 promotion legs all pass"}), encoding="utf-8")
        rc, out, err = run_cli(["complete", "--node", "A07", "--verdict", str(v_prom),
                                "--no-commit", "--json"], root)
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertEqual(res["tree_status"], "running")
        tree = json.loads((root / el.TREE_REL).read_text(encoding="utf-8"))
        self.assertEqual(tree["nodes"]["A07"]["status"], "running")

    def test_complete_commits_only_explicit_paths(self):
        root = make_root()
        seed_tree(root, [("A08", "running")])
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.com"], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "chore: init"], check=True)
        (root / "unrelated_dirty.txt").write_text("leave me", encoding="utf-8")
        verdict = root / "verdict.json"
        verdict.write_text(json.dumps({
            "node": "A08", "decision": "inconclusive_stop",
            "summary": "ambiguous Tier 1", "metrics": {"mp": 0.001},
        }), encoding="utf-8")
        rc, out, err = run_cli(["complete", "--node", "A08", "--verdict", str(verdict),
                                "--json"], root)
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertTrue(res["committed"])
        self.assertTrue(res["commit"]["sha"])
        show = subprocess.run(["git", "-C", str(root), "show", "--name-only", "--format=", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.split()
        self.assertNotIn("unrelated_dirty.txt", show)
        self.assertNotIn("verdict.json", show)
        self.assertIn("docs/research/orchestration/experiment_tree.json", [x.replace("\\", "/") for x in show])
        status = subprocess.run(["git", "-C", str(root), "status", "--porcelain"],
                                capture_output=True, text=True, check=True).stdout
        self.assertIn("?? unrelated_dirty.txt", status)

    def test_queue_batch_continues_on_tier1_fail_and_stops_on_promotion(self):
        root = make_root()
        seed_tree(root, [("A10", "proposed"), ("A11", "proposed")])
        writer = root / "make_verdict.py"
        writer.write_text(
            "import json,sys\n"
            "path,node,decision,summary=sys.argv[1:5]\n"
            "json.dump({'node':node,'decision':decision,'summary':summary},open(path,'w'))\n",
            encoding="utf-8",
        )
        p1 = write_plan(root, "A10", [{"name": "t1", "tier": 1, "argv": [
            sys.executable, str(writer), "{run_dir}/verdict.json", "A10", "prune_tier1_futility", "futile"]}])
        p2 = write_plan(root, "A11", [{"name": "t1", "tier": 1, "argv": [
            sys.executable, str(writer), "{run_dir}/verdict.json", "A11", "promote_tier2", "promising"]}])
        q = root / "queue.json"
        q.write_text(json.dumps({"schema": el.QUEUE_SCHEMA, "items": [
            {"plan": str(p1)}, {"plan": str(p2)}]}), encoding="utf-8")
        rc, out, err = run_cli(["queue", "--queue", str(q), "--no-commit", "--json"], root)
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertEqual(res["processed"], 2)
        self.assertEqual(res["stopped_reason"], "node_running_requires_attention")
        tree = json.loads((root / el.TREE_REL).read_text(encoding="utf-8"))
        self.assertEqual(tree["nodes"]["A10"]["status"], "fail")
        self.assertEqual(tree["nodes"]["A11"]["status"], "running")


class HarnessCheckTests(unittest.TestCase):
    def test_py_and_policy(self):
        root = make_root()
        good = root / "good.py"
        good.write_text("x = 1\n", encoding="utf-8")
        bad = root / "bad.py"
        bad.write_text("def nope(:\n", encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = hc.main(["--root", str(root), "--py", "good.py",
                          "--policy-message", "feat(harness): good message", "--json"])
        self.assertEqual(rc, 0, err.getvalue())
        data = json.loads(out.getvalue())
        self.assertTrue(data["ok"])
        self.assertEqual(data["total"], 2)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = hc.main(["--root", str(root), "--py", "bad.py", "--json"])
        self.assertEqual(rc, 1)
        self.assertFalse(json.loads(out.getvalue())["ok"])


class TokenLedgerTests(unittest.TestCase):
    def _db(self, root: Path) -> Path:
        p = root / "opencode.db"
        con = sqlite3.connect(p)
        con.execute("CREATE TABLE session_v2 (id TEXT, title TEXT, directory TEXT, cost REAL, "
                    "tokens_input INTEGER, tokens_output INTEGER, tokens_reasoning INTEGER, "
                    "tokens_cache_read INTEGER, tokens_cache_write INTEGER, time_created INTEGER, "
                    "time_updated INTEGER, agent TEXT, model TEXT, idle_outcome TEXT)")
        con.execute("CREATE TABLE session_message (id TEXT, session_id TEXT, type TEXT, seq INTEGER, "
                    "time_created INTEGER, time_updated INTEGER, data TEXT)")
        con.execute("CREATE TABLE session_part (message_id TEXT, session_id TEXT, ordinal INTEGER, "
                    "type TEXT, call_id TEXT, time_created INTEGER, time_updated INTEGER, data TEXT)")
        con.execute("INSERT INTO session_v2 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    ("ses_test", "Test session", "C:/GitHub/scrabble", 0.0, 30, 50, 20, 700, 0,
                     1_700_000_000_000, 1_700_003_600_000, "build", "muse", "succeeded"))
        a1 = json.dumps({"time": {"created": 1_700_000_001_000, "completed": 1_700_000_003_000},
                         "tokens": {"input": 10, "output": 20, "reasoning": 8,
                                    "cache": {"read": 300, "write": 0}}})
        a2 = json.dumps({"time": {"created": 1_700_000_010_000, "completed": 1_700_000_012_000},
                         "tokens": {"input": 20, "output": 30, "reasoning": 12,
                                    "cache": {"read": 400, "write": 0}}})
        comp = json.dumps({"tokens": {"input": 1, "output": 2, "reasoning": 0,
                                      "cache": {"read": 9, "write": 0}}})
        con.execute("INSERT INTO session_message VALUES (?,?,?,?,?,?,?)",
                    ("m1", "ses_test", "assistant", 1, 1_700_000_001_000, 1_700_000_001_000, a1))
        con.execute("INSERT INTO session_message VALUES (?,?,?,?,?,?,?)",
                    ("m2", "ses_test", "compaction", 2, 1_700_000_005_000, 1_700_000_005_000, comp))
        con.execute("INSERT INTO session_message VALUES (?,?,?,?,?,?,?)",
                    ("m3", "ses_test", "assistant", 3, 1_700_000_010_000, 1_700_000_010_000, a2))
        contrib = json.dumps({"type": "tool", "name": "shell",
                              "state": {"input": {"command": "python run_experiment.py --node A01"}}})
        poll = json.dumps({"type": "tool", "name": "shell",
                           "state": {"input": {"command": "Start-Sleep -Seconds 480; Get-Content a133_progress.jsonl"}}})
        con.execute("INSERT INTO session_part VALUES (?,?,?,?,?,?,?,?)",
                    ("m1", "ses_test", 0, "tool", "c1", 1, 1, contrib))
        con.execute("INSERT INTO session_part VALUES (?,?,?,?,?,?,?,?)",
                    ("m3", "ses_test", 0, "tool", "c2", 1, 1, poll))
        con.commit()
        con.close()
        return p

    def test_summary_phase_and_node(self):
        root = make_root()
        db = self._db(root)
        tree = root / "tree.json"
        tree.write_text(json.dumps({"nodes": {"ROOT": {}, "A01": {}}}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = tl.main(["--db", str(db), "--tree", str(tree), "--session", "ses_test", "--json"])
        self.assertEqual(rc, 0)
        res = json.loads(out.getvalue())
        s = res["sessions"][0]
        self.assertEqual(s["turns"], 2)
        self.assertEqual(s["compactions"], 1)
        self.assertEqual(s["tokens"]["input"], 30)
        self.assertEqual(s["tokens"]["cache_read"], 700)
        self.assertEqual(s["tokens"]["attended"], 730)
        self.assertEqual(s["max_attended_tokens"], 420)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = tl.main(["--db", str(db), "--tree", str(tree), "--session", "ses_test",
                          "--by", "phase", "--json"])
        self.assertEqual(rc, 0)
        groups = json.loads(out.getvalue())["groups"]
        self.assertIn("polling", groups)
        self.assertEqual(groups["polling"]["tokens"]["cache_read"], 400)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = tl.main(["--db", str(db), "--tree", str(tree), "--session", "ses_test",
                          "--by", "node", "--json"])
        self.assertEqual(rc, 0)
        groups = json.loads(out.getvalue())["groups"]
        self.assertIn("A01", groups)


if __name__ == "__main__":
    unittest.main()
