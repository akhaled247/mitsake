#!/usr/bin/env python3
"""Isolated deterministic tests for observability collectors/parsers/server.

Use synthetic fixtures in temp directories and a mock HTTP service. No live
research state is modified; no inference is triggered.
"""
from __future__ import annotations

import json
import http.client
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
OBS = HERE.parent
ROOT = OBS.parent
sys.path.insert(0, str(OBS))

import parsers  # noqa: E402
import collectors  # noqa: E402
import server as dash_server  # noqa: E402


def mk_temp():
    return Path(tempfile.mkdtemp(prefix="mitsake-observability-test-"))


class ParserTests(unittest.TestCase):
    def test_redaction(self):
        s = "python script.py --api_key=SECRET123 password: hunter2 TOKEN=abc BEARER_TOKEN=xyz normal=1"
        out = parsers.redact(s, 500)
        for secret in ("SECRET123", "hunter2", "abc", "xyz"):
            self.assertNotIn(secret, out)
        self.assertIn("<redacted>", out)
        self.assertIn("normal=1", out)
        pretty = parsers.redact("line1\npassword: hunter2\nline3", 500, collapse=False)
        self.assertIn("line1\n", pretty)
        self.assertNotIn("hunter2", pretty)
        self.assertIn("line3", pretty)

    def test_outcome_classification_all(self):
        cases = {
            "accepted and adopted": "Accepted",
            "validated improvement": "Accepted",
            "closed / screen gate failed": "Rejected",
            "closed / regressed; no advance": "Rejected",
            "closed / inconclusive result": "Inconclusive",
            "CLOSED / INFRASTRUCTURE FAILURE": "Failed",
            "closed / integrity stop, no outcome analysis": "Aborted",
            "screen gate passed; advance to confirmation": "Pending validation",
            "pending validation of independent seeds": "Pending validation",
            "Actionable failure mode diagnostic": "Recorded",
        }
        for text, expected in cases.items():
            self.assertEqual(parsers.classify_outcome(text), expected, text)
        self.assertEqual(parsers.classify_outcome(None), "Pending analysis")

    def test_jsonl_multiple_objects_and_partial(self):
        text = '{"experiment":"X1","outcome":"closed"}{"experiment":"X2","outcome":"inconclusive"}\n{bad json\n{"experiment":"X3","outcome":"ok"}'
        objs, issues = parsers.parse_jsonl_objects(text)
        self.assertEqual([o["experiment"] for o in objs], ["X1", "X2", "X3"])
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["line"], 2)

    def test_extract_record_metrics_and_config_groups(self):
        r1 = parsers.extract_experiment_record({
            "experiment": "M9001", "date": "2026-01-01", "hypothesis": "H1",
            "config": "20 fresh seat-swapped clusters, 40 games/arm; Macondo Zig v1.0.8, NWL23/WESPA, 4 workers, 2000ms clocks, 2100ms audit ceiling",
            "primary_metric": "paired cluster match points",
            "metrics": {"delta_mp": 0.05, "mp_ci95": [0.01, 0.09], "wdl_control": "10-0-10", "wdl_candidate": "12-0-8"},
            "outcome": "screen gate passed; advance to confirmation",
        })
        r2 = parsers.extract_experiment_record({
            "experiment": "M9002", "date": "2026-01-02", "hypothesis": "H2",
            "config": "60 fresh seat-swapped clusters, 120 games/arm; Macondo Zig v1.0.8, NWL23/WESPA, 4 workers, 2000ms clocks, 2100ms audit ceiling",
            "metrics": {"delta_mp": 0.02, "mp_ci95": [-0.01, 0.05]}, "outcome": "closed / confirmation gate failed",
        })
        self.assertEqual(r1["outcome_class"], "Pending validation")
        self.assertEqual(r2["outcome_class"], "Rejected")
        self.assertEqual(r1["metrics"]["sample_size"], "20 clusters, 40 games/arm")
        self.assertEqual(r1["config_group"]["key"], r2["config_group"]["key"], "count normalization should group compatible configs")
        r3 = parsers.extract_experiment_record({"experiment": "M9003", "config": "20 clusters, 40 games/arm; Quackle 1.x, CSW24, 1 worker", "outcome": "inconclusive"})
        self.assertNotEqual(r1["config_group"]["key"], r3["config_group"]["key"])

    def test_eta_stable_variable_indeterminate_and_paused(self):
        stable = parsers.eta_from_completion_times([10.0, 10.1, 9.9, 10.0, 10.05, 9.95, 10.02, 9.98, 10.01], 10)
        self.assertTrue(stable["available"]); self.assertEqual(stable["confidence"], "high"); self.assertAlmostEqual(stable["eta_seconds"], 100.0, delta=1.0)
        self.assertLessEqual(stable["eta_low_seconds"], stable["eta_seconds"]); self.assertGreaterEqual(stable["eta_high_seconds"], stable["eta_seconds"])
        var = parsers.eta_from_completion_times([5.0, 40.0, 8.0, 60.0, 10.0], 4)
        self.assertIn(var["confidence"], ("moderate", "low")); self.assertGreater(var["eta_high_seconds"], var["eta_low_seconds"])
        ind = parsers.eta_from_completion_times([], 10)
        self.assertFalse(ind["available"]); self.assertEqual(ind["status"], "indeterminate")
        complete = parsers.eta_from_completion_times([10.0], 0)
        self.assertTrue(complete["available"]); self.assertEqual(complete["eta_seconds"], 0)
        low_override = parsers.eta_from_completion_times([10.0] * 10, 5, confidence_override="low")
        self.assertEqual(low_override["confidence"], "low")
        # paused workload: remaining >0 with no new completion timing still yields prior/indeterminate, never zero
        paused = parsers.eta_from_completion_times([], 5, wall_times_s=None)
        self.assertFalse(paused["available"]); self.assertEqual(paused["remaining_units"], 5)

    def test_lowercase_m_script_command_extracts_base_id(self):
        f = parsers.parse_job_command_features(
            "$log='x'; & .\\.venv\\Scripts\\python.exe scripts\\m1473_panel_tools.py run main control"
        )
        ids = f.get("experiment_ids", {})
        self.assertIn("M1473", ids.get("base_ids", []))
        # case-insensitive process attribution for lowercase script paths
        a = parsers.attribution_for_process(
            {"pid": 1, "ppid": 0, "name": "python.exe",
             "command": "python.exe scripts\\m1473_panel_tools.py run main control"},
            [{"base_id": "M1473", "id": "M1473", "arm_ids": ["M1473_main_control"]}], {})
        self.assertEqual(a["group"], "main_job")
        self.assertIn("M1473", a.get("experiment_id") or "")

    def test_direct_panel_run_arms_and_script_base_id(self):
        cmd = r"""$log='C:\x\M9001_old.log'; & python scripts\m9002_panel_tools.py run main control *>> $log; if ($c -eq 0) { & python scripts\m9002_panel_tools.py run main candidate }"""
        f = parsers.parse_job_command_features(cmd)
        ids = f["experiment_ids"]
        self.assertIn("M9001", ids["base_ids"])
        self.assertIn("M9002", ids["base_ids"])
        self.assertEqual(ids["script_base_ids"], ["M9002"])
        self.assertEqual(ids["arms"], ["control", "candidate"])

    def test_command_feature_extraction_and_prereg(self):
        cmd = r'''$experiments=...; foreach($arm in @('control','candidate')) { $id="M9004_main_$arm"; $argsList=@('scripts\ex043_macondo_panel.py','--base-seed','20304001','--games','120','--search-workers','4','--search-total-decision-deadline-ms','2000'); if($arm -eq 'candidate'){$argsList += '--search-pair-trial-samples'} }'''
        f = parsers.parse_job_command_features(cmd)
        self.assertEqual(f["experiment_ids"]["base_ids"], ["M9004"])
        self.assertEqual(f["experiment_ids"]["arms"], ["control", "candidate"])
        self.assertEqual(f["games"], 120); self.assertEqual(f["base_seed"], 20304001)
        self.assertEqual(f["workers"], 4); self.assertEqual(f["decision_deadline_ms"], 2000)
        md = """\ufeff# M9004: synthetic confirmation\n\n## Question and hypothesis\n\nTesting shared sampling versus baseline.\n\n## Arms and conditions\n\n- Control: standard sampling.\n- Candidate: shared sampled worlds.\n\n## Acceptance criteria\n\nGate: delta >= +0.02 and positive spread.\n"""
        p = parsers.parse_preregistration(md)
        self.assertEqual(p["title"], "M9004: synthetic confirmation")
        self.assertIn("shared sampling", p["hypothesis"])
        self.assertIn("standard sampling", p["baseline"])
        self.assertIn("shared sampled worlds", p["candidate"])
        self.assertIn("delta >= +0.02", p["acceptance"])

    def test_closeout_bom_and_id(self):
        md = "\ufeff# M9009 closeout - infrastructure failure\n\n**CLOSED / INFRASTRUCTURE FAILURE / NO STRENGTH INFERENCE.** No summary.\n"
        c = parsers.parse_closeout_markdown(md, "C:/repo/vault/M9009_closeout.md", 1234567890)
        self.assertEqual(c["id"], "M9009"); self.assertEqual(c["outcome_class"], "Failed"); self.assertIn("NO STRENGTH INFERENCE", c["outcome"])


class ActiveProjectTests(unittest.TestCase):
    TASK_FIXTURE = (
        "## 0. Active project: neural reset (owner directive, 2026-12-30)\n"
        "The primary project is now the **neural reset** specified in\n"
        "[`docs/research/architecture/TEST_WHITEPAPER.md`](docs/research/architecture/TEST_WHITEPAPER.md).\n"
        "- **Branch:** develop on `test-branch` (created from current HEAD).\n"
        "- **Current authorized stage:** **M-1 only** (whitepaper Sections 4 and 8).\n"
        "  Record the report. **M0-M5 remain held** until owner approval after M-1.\n"
    )
    WHITE_PAPER_FIXTURE = "# Mitsake Neural Reset Whitepaper: Low-End Learned Evaluation First (Revision 2.2)\n"
    EXPECTED = {
        "name": "neural reset",
        "label": "Neural reset / Low-End Learned Evaluation First",
        "branch": "test-branch",
        "authorized_stage": "M-1 only",
        "held": "M0-M5 remain held",
        "whitepaper_path": "docs/research/architecture/TEST_WHITEPAPER.md",
    }

    def test_parse_active_project_from_task_and_whitepaper(self):
        out = parsers.parse_active_project(self.TASK_FIXTURE, self.WHITE_PAPER_FIXTURE)
        for key, expected in self.EXPECTED.items():
            self.assertEqual(out[key], expected, key)
        self.assertEqual(out["source"], "TASK.md")
        empty = parsers.parse_active_project("")
        self.assertIsNone(empty["label"])
        self.assertIsNone(empty["branch"])

    def test_active_project_collector_and_snapshot(self):
        d = mk_temp()
        (d / "TASK.md").write_text(self.TASK_FIXTURE, encoding="utf-8")
        wp = d / "docs" / "research" / "architecture"
        wp.mkdir(parents=True)
        (wp / "TEST_WHITEPAPER.md").write_text(self.WHITE_PAPER_FIXTURE, encoding="utf-8")
        cfg = collectors.ServiceConfig(); cfg.root = d
        coll = collectors.ExperimentCollector(cfg, collectors.DirCache(d, ttl=0), collectors.JsonFileCache(ttl=0))
        with mock.patch.object(collectors, "TASK_MD", d / "TASK.md"), \
             mock.patch.object(collectors, "ROOT", d):
            out = coll._active_project()
        self.assertTrue(out["available"])
        self.assertEqual(out["label"], self.EXPECTED["label"])
        self.assertEqual(out["branch"], "test-branch")
        snap = SnapshotRobustnessTests._snap({"experiments": {
            "active_experiments": [], "active_project": {"label": "Neural reset / X", "branch": "neural-reset"}}})
        self.assertEqual(snap["active_project"]["branch"], "neural-reset")

    def test_active_project_and_tree_ui_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        css = (OBS / "static" / "styles.css").read_text(encoding="utf-8")
        index = (OBS / "static" / "index.html").read_text(encoding="utf-8")
        for token in ("renderActiveProject", "active_project", "View whitepaper",
                      "data-view=\"tree\""):
            self.assertIn(token, app + index)
        self.assertIn(">Experiment tree<", index)
        self.assertIn(".active-project", css)
        self.assertIn("repeat(5, minmax(0, 1fr))", css)
        # Legacy/suspended markings and the All A experiments strip card are removed.
        for token in ("Legacy tree", "Legacy Experiment tree (suspended)",
                      "Suspended historical record only", "All A experiments",
                      "Legacy suspended queue"):
            self.assertNotIn(token, app + index)


class MarkdownModalTests(unittest.TestCase):
    @staticmethod
    def _extract(app, marker):
        start = app.index(marker)
        brace = app.index("{", start)
        depth = 0
        for i in range(brace, len(app)):
            if app[i] == "{":
                depth += 1
            elif app[i] == "}":
                depth -= 1
                if depth == 0:
                    return app[start:i + 1]
        raise AssertionError(f"unterminated function at {marker}")

    def test_markdown_renderer_blocks_and_inline(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        css = (OBS / "static" / "styles.css").read_text(encoding="utf-8")
        index = (OBS / "static" / "index.html").read_text(encoding="utf-8")
        for token in ("renderMarkdownInto", "appendInline", "highlightTextNodes", "md-formatted"):
            self.assertIn(token, app)
        self.assertIn(".artifact-body.md-formatted", css)
        self.assertIn('<div id="modal-body"', index)
        md = ("# Title\n\nPara **bold** and `code` and [x](https://example.com/a).\n\n"
              "- one\n- two\n  - nested\n\n1. first\n2. second\n\n"
              "| A | B |\n|---|---|\n| **x** | y |\n\n> quoted\n\n```\nraw <b>\n```\n")
        fake_dom = """
class FakeNode {}
class FakeText extends FakeNode { constructor(v) { super(); this.nodeType = 3; this.nodeValue = v; } }
class FakeEl extends FakeNode {
  constructor(tag) { super(); this.nodeType = 1; this.tagName = tag.toUpperCase(); this.children = []; this.attrs = {}; this.dataset = {}; this.style = {}; this._text = ''; }
  appendChild(c) { this.children.push(c); return c; }
  setAttribute(k, v) { this.attrs[k] = v; }
  get lastElementChild() { const els = this.children.filter(c => c.nodeType === 1); return els.length ? els[els.length - 1] : null; }
  set textContent(v) { this._text = v; this.children = []; }
  get textContent() { return this._text + this.children.map(c => c.nodeType === 3 ? c.nodeValue : c.textContent).join(''); }
}
global.Node = FakeNode;
global.document = { createElement: (t) => new FakeEl(t), createTextNode: (v) => new FakeText(v), createDocumentFragment: () => new FakeEl('fragment') };
"""
        harness = fake_dom + "\n" + self._extract(app, "function h(tag, attrs, ...children) {") + "\n" \
            + self._extract(app, "function appendInline(parent, text) {") + "\n" \
            + self._extract(app, "function renderMarkdownInto(container, text) {") + "\nconst root = new FakeEl('div');\n" \
            + "renderMarkdownInto(root, " + json.dumps(md) + ");\n" + """
function findAll(node, tag, out = []) { if (node.nodeType === 1 && node.tagName === tag) out.push(node); for (const c of node.children || []) findAll(c, tag, out); return out; }
function assert(cond, msg) { if (!cond) { console.error(msg); process.exit(1); } }
assert(findAll(root, 'H1').length === 1 && findAll(root, 'H1')[0].textContent === 'Title', 'h1');
assert(findAll(root, 'STRONG').length >= 2, 'strong');
assert(findAll(root, 'CODE').length >= 2, 'code inline+fence');
assert(findAll(root, 'UL').length >= 2, 'nested ul');
assert(findAll(root, 'OL').length === 1 && findAll(root, 'OL')[0].children.length === 2, 'ol');
assert(findAll(root, 'TABLE').length === 1, 'table');
assert(findAll(root, 'TH').length === 2 && findAll(root, 'TD').length === 2, 'table cells');
assert(findAll(root, 'BLOCKQUOTE').length === 1, 'blockquote');
assert(findAll(root, 'PRE')[0].textContent.includes('<b>'), 'fence raw text');
const anchors = findAll(root, 'A');
assert(anchors.length === 1 && anchors[0].attrs.href === 'https://example.com/a', 'link href');
console.log('ok');
"""
        script = mk_temp() / "markdown_harness.js"
        script.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(["node", str(script)], capture_output=True, text=True, timeout=15)
        except FileNotFoundError:
            self.skipTest("node not available for JS behavioral test")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("ok", proc.stdout)


class GitHubLinkTests(unittest.TestCase):
    def test_github_link_points_to_neural_reset_commits(self):
        index = (OBS / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="https://github.com/akhaled247/mitsake/commits/neural-reset"', index)
        self.assertIn('title="GitHub commits on neural-reset"', index)
        self.assertNotIn("commits/develop", index)


class PredictionDateTests(unittest.TestCase):
    def test_axxx_completion_estimator_trailing_and_fallback(self):
        from datetime import datetime, timedelta, timezone
        def ms(dt):
            return int(dt.timestamp() * 1000)
        def iso(dt):
            return dt.astimezone(timezone.utc).isoformat()
        now = datetime(2026, 1, 8, tzinfo=timezone.utc)
        nodes = [{"id": f"A{i}", "status": "fail", "updated_at": iso(now - timedelta(days=1))} for i in range(1, 8)]
        nodes += [{"id": f"A{100 + i}", "status": "proposed", "updated_at": iso(now - timedelta(days=30))} for i in range(40)]
        nodes += [{"id": "RECOVERY-1", "status": "proposed", "updated_at": iso(now)},
                  {"id": "M9001", "status": "proposed", "updated_at": iso(now)}]
        est = parsers.estimate_axxx_completion(nodes, ms(now))
        self.assertEqual(est["total_axxx"], 47)
        self.assertEqual(est["terminal_axxx"], 7)
        self.assertEqual(est["remaining_axxx"], 40)
        self.assertEqual(est["rate_per_day"], 1.0)
        self.assertEqual(est["window_days"], 7.0)
        self.assertEqual(est["predicted_at_ms"], ms(now + timedelta(days=40)))
        # Overall-span fallback when nothing terminal in trailing 7d.
        now2 = datetime(2026, 1, 20, tzinfo=timezone.utc)
        base = datetime(2026, 1, 1, tzinfo=timezone.utc)
        nodes2 = [{"id": f"A{i}", "status": "success", "updated_at": iso(base + timedelta(days=i))} for i in range(10)]
        nodes2 += [{"id": f"A{50 + i}", "status": "proposed", "updated_at": iso(base)} for i in range(10)]
        est2 = parsers.estimate_axxx_completion(nodes2, ms(now2))
        self.assertEqual(est2["remaining_axxx"], 10)
        self.assertAlmostEqual(est2["rate_per_day"], 10 / 9, places=3)
        self.assertEqual(est2["predicted_at_ms"], ms(now2 + timedelta(days=9)))
        # Nothing remaining: predicted at latest terminal update.
        est3 = parsers.estimate_axxx_completion(nodes2[:10], ms(now2))
        self.assertEqual(est3["remaining_axxx"], 0)
        self.assertEqual(est3["predicted_at_ms"], ms(base + timedelta(days=9)))

    def test_axxx_completion_collector_and_snapshot(self):
        from datetime import datetime, timedelta, timezone
        now = datetime(2026, 1, 8, tzinfo=timezone.utc)
        fixed_ms = int(now.timestamp() * 1000)
        upd = (now - timedelta(days=1)).astimezone(timezone.utc).isoformat()
        d = mk_temp()
        tree_path = d / "experiment_tree.json"
        nodes = {f"A{i}": {"id": f"A{i}", "status": "fail", "updated_at": upd} for i in range(1, 8)}
        nodes.update({f"A{100 + i}": {"id": f"A{100 + i}", "status": "proposed", "updated_at": upd} for i in range(20)})
        tree_path.write_text(json.dumps({"nodes": nodes}), encoding="utf-8")
        cfg = collectors.ServiceConfig(); cfg.root = d
        coll = collectors.ExperimentCollector(cfg, collectors.DirCache(d, ttl=0), collectors.JsonFileCache(ttl=0))
        with mock.patch.object(collectors, "EXPERIMENT_TREE_PATH", tree_path), \
             mock.patch.object(collectors, "now_ms", return_value=fixed_ms):
            est = coll._axxx_completion()
        self.assertEqual(est["remaining_axxx"], 20)
        self.assertEqual(est["predicted_at_ms"], fixed_ms + 20 * 86_400_000)
        snap = SnapshotRobustnessTests._snap({"experiments": {
            "active_experiments": [], "axxx_completion": {"predicted_at_ms": 123, "remaining_axxx": 5}}})
        self.assertEqual(snap["axxx_completion"]["predicted_at_ms"], 123)

    def test_prediction_ui_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        for token in ("fmtDateTime", "runs out", "label = runoutText",
                      "monthlyRunout", "monthly runs out"):
            self.assertIn(token, app)
        self.assertNotIn("All A experiments", app)
        self.assertNotIn("kpiItem('Agent'", app)


class Tier2ChunkTests(unittest.TestCase):
    def test_parse_chunked_panel_run_parent_only(self):
        cmd = (r'"python.exe" docs\research\tools\early_rack_board_panel_dev.py '
               r'--a133-edge-migration --base-seed 1548000001 --clusters 160 '
               r'--chunk-clusters 4 --workers 2 --out C:\tmp\panel_out')
        run = parsers.parse_chunked_panel_run(cmd)
        self.assertEqual(run["clusters"], 160)
        self.assertEqual(run["chunk_clusters"], 4)
        self.assertEqual(run["chunks_per_arm"], 40)
        self.assertEqual(run["total_chunks"], 80)
        self.assertEqual(run["out_dir"], r"C:\tmp\panel_out")
        ceil_run = parsers.parse_chunked_panel_run(cmd.replace("--clusters 160", "--clusters 161"))
        self.assertEqual(ceil_run["total_chunks"], 82)
        # Child chunk processes and unrelated commands are not parents.
        self.assertIsNone(parsers.parse_chunked_panel_run(
            "python ex043_macondo_panel.py --base-seed 1548000145 --games 8 --json-out C:\\tmp\\x_panel.json"))
        self.assertIsNone(parsers.parse_chunked_panel_run(""))
        self.assertIsNone(parsers.parse_chunked_panel_run(
            "python early_rack_board_panel_dev.py --clusters 160"))

    def test_process_collector_tolerates_raw_control_chars_from_powershell_json(self):
        pc = collectors.ProcessCollector(collectors.ServiceConfig())
        raw = '[{"ProcessId": 99, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python tool.py --x=\x01\x02", "WorkingSetSize": 1, "UserModeTime": 0, "KernelModeTime": 0}]'
        fake = mock.Mock(returncode=0, stdout=raw, stderr="")
        with mock.patch("collectors.subprocess.run", return_value=fake):
            rows = pc._query()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["ProcessId"], 99)
        self.assertIn("\x01", rows[0]["CommandLine"])

    def test_process_collector_counts_completed_chunks(self):
        d = mk_temp()
        for i in range(3):
            (d / f"candidate_{i}_panel.json").write_text("{}", encoding="utf-8")
        (d / "candidate_0_progress.jsonl").write_text("{}\n", encoding="utf-8")
        (d / "summary.json").write_text("{}", encoding="utf-8")
        pc = collectors.ProcessCollector(collectors.ServiceConfig())
        sample = [{
            "ProcessId": 4242, "ParentProcessId": 1, "Name": "python.exe",
            "CreationDate": "2026-01-01T00:00:00",
            "CommandLine": f"python early_rack_board_panel_dev.py --clusters 160 --chunk-clusters 4 --out {d}",
            "WorkingSetSize": 1024, "UserModeTime": 0, "KernelModeTime": 0,
        }]
        with mock.patch.object(pc, "_query", return_value=sample):
            out = pc.collect()
        tier2 = out["tier2_chunks"]
        self.assertEqual(tier2["completed_chunks"], 3)
        self.assertEqual(tier2["total_chunks"], 80)
        self.assertTrue(tier2["running"])
        self.assertEqual(tier2["pid"], 4242)
        self.assertNotIn("out_dir", tier2)

    def test_snapshot_surfaces_tier2_chunks_and_goal_pill_tokens(self):
        snap = SnapshotRobustnessTests._snap({"processes": {
            "processes": [],
            "tier2_chunks": {"completed_chunks": 79, "total_chunks": 80, "running": True},
        }})
        self.assertEqual(snap["processes"]["tier2_chunks"]["completed_chunks"], 79)
        self.assertEqual(snap["processes"]["tier2_chunks"]["total_chunks"], 80)
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        for token in ("tier2_chunks", "tier2.running",
                      "`tier2 chunks ${tier2.completed_chunks}/${tier2.total_chunks}`",
                      "goalText"):
            self.assertIn(token, app)


class ProgressTrackerTests(unittest.TestCase):
    def test_incremental_partial_malformed_rotation_arms(self):
        d = mk_temp(); p = d / "M9001_main_control_progress.jsonl"
        tr = collectors.ProgressTracker()
        # partial first line, then completion of partial in same file
        full = {"record_type": "panel_start", "experiment_id": "M9001_main_control", "games": 3, "started_unix_ns": 1_000_000_000_000,
                "opponent_id": "mock-opp", "base_seed": 1}
        line = json.dumps(full) + "\n"
        p.write_text(line[:20], encoding="utf-8")
        tr.update(p); self.assertEqual(tr.panel, {})
        with p.open("a", encoding="utf-8") as f: f.write(line[20:])
        tr.update(p); self.assertEqual(tr.panel["games"], 3); self.assertEqual(tr.panel["experiment_id"], "M9001_main_control")
        with p.open("a", encoding="utf-8") as f:
            for i in range(2):
                f.write(json.dumps({"record_type": "game_start", "game_index": i, "started_unix_ns": (1 + i) * 1_000_000_000_000}) + "\n")
                f.write(json.dumps({"record_type": "game_complete", "game_index": i, "completed_unix_ns": (1 + i) * 1_000_000_000_000 + 5_000_000_000,
                                    "row": {"wall_seconds": 5, "spread_search": i}}) + "\n")
            f.write("{broken json\n")
            f.write(json.dumps({"record_type": "game_error", "error": "timeout"}) + "\n")
        tr.update(p); s = tr.summary()
        self.assertEqual(s["completed"], 2); self.assertEqual(s["started"], 2); self.assertEqual(s["malformed_lines"], 1); self.assertEqual(s["errors"], 1)
        self.assertEqual(s["expected"], 3); self.assertEqual(len(s["completion_times"]), 2)
        # incremental no double count
        tr.update(p); self.assertEqual(tr.summary()["completed"], 2)
        # rotation/truncation resets counters
        p.write_text(json.dumps({"record_type": "panel_start", "games": 2}) + "\n" + json.dumps({"record_type": "game_complete", "game_index": 0, "completed_unix_ns": 2_000_000_000_000}) + "\n", encoding="utf-8")
        tr.update(p); s2 = tr.summary()
        self.assertEqual(s2["expected"], 2); self.assertEqual(s2["completed"], 1); self.assertEqual(s2["errors"], 0)
        # missing file does not crash and is flagged
        p.unlink(); tr2 = collectors.ProgressTracker(); tr2.update(p); self.assertTrue(tr2.missing)

    def test_missing_and_malformed_progress_no_crash(self):
        d = mk_temp(); p = d / "p.jsonl"; p.write_text("\n\nnot-json\n{rubbish", encoding="utf-8")
        tr = collectors.ProgressTracker().update(p)
        self.assertEqual(tr.malformed, 1); self.assertEqual(tr.completed, 0)

    def test_progress_tracker_resets_on_replaced_file_identity(self):
        d = mk_temp(); p = d / "M9001_main_control_progress.jsonl"
        old = [
            {"record_type": "panel_start", "experiment_id": "M9001_main_control", "games": 1},
            {"record_type": "game_complete", "game_index": 0, "completed_unix_ns": 1_000_000_000_000},
        ]
        p.write_text("\n".join(json.dumps(x) for x in old) + "\n", encoding="utf-8")
        old_size = p.stat().st_size
        if not getattr(p.stat(), "st_ino", 0):
            self.skipTest("filesystem does not expose stable file identity")
        tr = collectors.ProgressTracker().update(p)
        self.assertEqual(tr.summary()["completed"], 1)
        new = [
            {"record_type": "panel_start", "experiment_id": "M9001_main_control", "games": 5},
            {"record_type": "game_complete", "game_index": 0, "completed_unix_ns": 2_000_000_000_000},
            {"record_type": "game_complete", "game_index": 1, "completed_unix_ns": 3_000_000_000_000},
            {"record_type": "game_complete", "game_index": 2, "completed_unix_ns": 4_000_000_000_000},
        ]
        tmp = d / "replacement.tmp"
        tmp.write_text("\n".join(json.dumps(x) for x in new) + "\n", encoding="utf-8")
        self.assertGreater(tmp.stat().st_size, old_size)
        os.replace(tmp, p)
        s = tr.update(p).summary()
        self.assertEqual(s["completed"], 3)
        self.assertEqual(s["expected"], 5)


class ProcessAttributionTests(unittest.TestCase):
    def test_attribution_main_child_harness_uncertain_opencode(self):
        active = [{"base_id": "M9001", "id": "M9001", "arm_ids": ["M9001_main_control"]}]
        procs = {
            10: {"pid": 10, "ppid": 1, "name": "powershell.exe", "command": "$id='M9001_main_control'"},
            11: {"pid": 11, "ppid": 10, "name": "python.exe", "command": "ex043_macondo_panel.py --experiment-id M9001_main_control"},
            12: {"pid": 12, "ppid": 11, "name": "macondo-zig.exe", "command": "macondo-zig.exe"},
            13: {"pid": 13, "ppid": 1, "name": "python.exe", "command": "observability/server.py"},
            14: {"pid": 14, "ppid": 1, "name": "python.exe", "command": "mitsake/scripts/random_unlinked.py"},
            15: {"pid": 15, "ppid": 1, "name": "opencode.exe", "command": "opencode"},
        }
        a10 = parsers.attribution_for_process(procs[10], active, procs)
        a11 = parsers.attribution_for_process(procs[11], active, procs)
        a12 = parsers.attribution_for_process(procs[12], active, procs)
        a13 = parsers.attribution_for_process(procs[13], active, procs)
        a14 = parsers.attribution_for_process(procs[14], active, procs)
        a15 = parsers.attribution_for_process(procs[15], active, procs)
        self.assertEqual(a10["group"], "main_job"); self.assertEqual(a10["base_id"], "M9001")
        self.assertEqual(a11["group"], "main_job"); self.assertEqual(a11["experiment_id"], "M9001_main_control"); self.assertEqual(a11["confidence"], "direct")
        self.assertEqual(a12["group"], "main_job"); self.assertEqual(a12["confidence"], "inherited")
        self.assertEqual(a13["group"], "harness")
        self.assertEqual(a14["group"], "uncertain")
        self.assertEqual(a15["group"], "opencode_service")

    def test_process_collector_cpu_pid_reuse_and_disappearance(self):
        d = mk_temp(); cfg = collectors.ServiceConfig(); cfg.root = d
        pc = collectors.ProcessCollector(cfg)
        t = {"now": 100.0}
        def fake_time(): return t["now"]
        creation = "2026-01-01T00:00:00"
        sample1 = [{"ProcessId": 100, "ParentProcessId": 1, "Name": "python.exe", "CreationDate": creation,
                    "CommandLine": "python ex043_macondo_panel.py --experiment-id M9001", "WorkingSetSize": 2048,
                    "UserModeTime": 10_000_000, "KernelModeTime": 0}]
        sample2 = [{"ProcessId": 100, "ParentProcessId": 1, "Name": "python.exe", "CreationDate": creation,
                    "CommandLine": "python ex043_macondo_panel.py --experiment-id M9001", "WorkingSetSize": 3000,
                    "UserModeTime": 30_000_000, "KernelModeTime": 0}]
        with mock.patch.object(pc, "_query", side_effect=[sample1, sample2]), mock.patch("collectors.time.time", side_effect=fake_time):
            r1 = pc.collect()
            self.assertEqual(len(r1["processes"]), 1); self.assertIsNone(r1["processes"][0]["cpu_percent"])
            t["now"] = 110.0
            r2 = pc.collect()
            p = r2["processes"][0]
            self.assertAlmostEqual(p["cpu_seconds"], 3.0, places=2); self.assertAlmostEqual(p["cpu_percent"], 20.0, places=1)
            # PID disappears -> recent_ended; new process with same PID different creation must be distinct and no stale CPU delta
            t["now"] = 120.0
            sample3 = [{"ProcessId": 100, "ParentProcessId": 1, "Name": "python.exe", "CreationDate": "2026-01-01T00:00:20",
                        "CommandLine": "python ex043_macondo_panel.py --experiment-id M9002", "WorkingSetSize": 4000,
                        "UserModeTime": 5_000_000, "KernelModeTime": 0}]
            with mock.patch.object(pc, "_query", return_value=sample3):
                r3 = pc.collect()
            self.assertEqual(len(r3["processes"]), 1); self.assertIsNone(r3["processes"][0]["cpu_percent"])
            self.assertTrue(any("process disappeared" in x["observed"] for x in r3["recent_ended"]))

    def test_category_heuristic(self):
        self.assertEqual(parsers.process_category("macondo-zig.exe", "x"), "opponent_engine")
        self.assertEqual(parsers.process_category("python.exe", "python scripts/ex043_macondo_panel.py --games 10"), "benchmark_runner")
        self.assertEqual(parsers.process_category("python.exe", "observability/server.py"), "harness_infrastructure")
        self.assertEqual(parsers.process_category("powershell.exe", "$id='M1468_main_control'"), "shell_launcher")


class CollectorIntegrationTests(unittest.TestCase):
    def test_missing_prereg_and_malformed_records(self):
        d = mk_temp(); d_cache = collectors.DirCache(d, ttl=0)
        self.assertEqual(parsers.parse_preregistration("")["title"], None)
        p = d / "experiments.jsonl"; p.write_text('{"experiment":"M1","outcome":"accepted"}{"experiment":"M2"}\n{broken\n', encoding="utf-8")
        objs, issues = parsers.parse_jsonl_objects(p.read_text())
        self.assertEqual(len(objs), 2); self.assertEqual(len(issues), 1)

    def test_multiple_concurrent_active_experiments_and_progress(self):
        d = mk_temp(); entries_dir = d / "experiments"; entries_dir.mkdir()
        # two synthetic active jobs
        base1 = entries_dir / "M9001_main_control_progress.jsonl"
        lines = [{"record_type": "panel_start", "experiment_id": "M9001_main_control", "games": 2, "started_unix_ns": 1_000_000_000_000}]
        for i in range(2):
            lines.append({"record_type": "game_complete", "game_index": i, "completed_unix_ns": (1 + i * 10) * 1_000_000_000_000, "row": {"wall_seconds": 10, "spread_search": 1}})
        base1.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
        base2 = entries_dir / "M9002_main_candidate_progress.jsonl"
        base2.write_text(json.dumps({"record_type": "panel_start", "experiment_id": "M9002_main_candidate", "games": 1, "started_unix_ns": 2_000_000_000_000}) + "\n", encoding="utf-8")
        cfg = collectors.ServiceConfig(); cfg.root = d
        coll = collectors.ExperimentCollector(cfg, collectors.DirCache(entries_dir, ttl=0), collectors.JsonFileCache(ttl=0))
        jobs = [
            {"id": "sh_1", "session_id": "s", "kind": "shell", "title": "job1", "status": "running", "output_preview": None, "error_preview": None, "time_created": 1000, "time_updated": 2000, "shell_id": "sh_1",
             "command_full": "foreach($arm in @('control','candidate')) { $id=\"M9001_main_$arm\"; --games 2 } ex043_macondo_panel.py"},
            {"id": "sh_2", "session_id": "s", "kind": "shell", "title": "job2", "status": "running", "output_preview": None, "error_preview": None, "time_created": 3000, "time_updated": 4000, "shell_id": "sh_2",
             "command_full": "foreach($arm in @('control','candidate')) { $id=\"M9002_main_$arm\"; --games 1 } ex043_macondo_panel.py"},
        ]
        coll._jobs = lambda sid: (jobs, None)
        coll._recent_records = lambda: ([], [])
        coll._checkpoint_text = lambda: "**Git HEAD:** abc1234; **Objective:** synthetic"
        coll._git_head = lambda: "abc1234"
        coll._find_prereg = lambda base, entries: None
        coll._audit_summary = lambda base, entries: []
        coll._exit_artifacts = lambda arms, entries: []
        with mock.patch.object(collectors, "EXPERIMENTS_DIR", entries_dir):
            out = coll.collect()
        ids = [e["id"] for e in out["active_experiments"]]
        self.assertEqual(sorted(ids), ["M9001", "M9002"])
        e1 = next(e for e in out["active_experiments"] if e["id"] == "M9001")
        self.assertEqual(e1["progress"]["completed_units"], 2); self.assertEqual(e1["progress"]["expected_units"], 4)
        self.assertTrue(e1["eta"]["available"])
        e2 = next(e for e in out["active_experiments"] if e["id"] == "M9002")
        self.assertEqual(e2["progress"]["expected_units"], 2); self.assertEqual(e2["progress"]["completed_units"], 0)
        self.assertFalse(e2["eta"]["available"])

    def test_json_file_cache_separates_limits(self):
        d = mk_temp(); p = d / "sample.txt"; p.write_text("0123456789", encoding="utf-8")
        cache = collectors.JsonFileCache(ttl=60)
        v1, err1, _ = cache.read(p, max_bytes=4)
        v2, err2, _ = cache.read(p, max_bytes=10)
        self.assertIsNone(err1); self.assertIsNone(err2)
        self.assertEqual(v1, "0123"); self.assertEqual(v2, "0123456789")

    def test_experiment_collector_direct_runs_arm_order_exits_and_audits(self):
        d = mk_temp(); entries_dir = d / "experiments"; entries_dir.mkdir()

        def write(name, lines):
            (entries_dir / name).write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")

        write("M9002_main_control_progress.jsonl", [
            {"record_type": "panel_start", "experiment_id": "M9002_main_control", "games": 1, "started_unix_ns": 1_000_000_000_000},
            {"record_type": "game_complete", "game_index": 0, "completed_unix_ns": 11_000_000_000_000, "row": {"wall_seconds": 10}},
        ])
        write("M9002_main_candidate_progress.jsonl", [
            {"record_type": "panel_start", "experiment_id": "M9002_main_candidate", "games": 2, "started_unix_ns": 2_000_000_000_000},
            {"record_type": "game_start", "game_index": 0, "started_unix_ns": 3_000_000_000_000},
        ])
        write("M9001_main_control_progress.jsonl", [
            {"record_type": "panel_start", "experiment_id": "M9001_main_control", "games": 9},
        ])
        (entries_dir / "M9002_main_control_exit.json").write_text(
            json.dumps({"experiment": "M9002_main_control", "exit_code": 0}), encoding="utf-8")
        (entries_dir / "M9002_smoke_control_audit.json").write_text(
            json.dumps({"experiment": "M9002_smoke_control", "stage": "integrity_pass", "integrity_errors": []}), encoding="utf-8")
        job = {"id": "sh_1", "session_id": "s", "kind": "shell", "title": "job", "status": "running",
               "output_preview": None, "error_preview": None, "time_created": 1000, "time_updated": 2000,
               "command_full": r"$log='C:\x\M9001_old.log'; & python scripts\m9002_panel_tools.py run main control; if ($c -eq 0) { & python scripts\m9002_panel_tools.py run main candidate }"}
        cfg = collectors.ServiceConfig(); cfg.root = d
        coll = collectors.ExperimentCollector(cfg, collectors.DirCache(entries_dir, ttl=0), collectors.JsonFileCache(ttl=0))
        coll._jobs = lambda sid: ([job], None)
        coll._recent_records = lambda: ([], [])
        coll._checkpoint_text = lambda: "**Git HEAD:** abc1234; **Objective:** synthetic"
        coll._git_head = lambda: "abc1234"
        coll._find_prereg = lambda base, entries: None
        with mock.patch.object(collectors, "EXPERIMENTS_DIR", entries_dir):
            out = coll.collect()
        self.assertEqual([e["id"] for e in out["active_experiments"]], ["M9002"])
        exp = out["active_experiments"][0]
        self.assertEqual([a["arm"] for a in exp["arms"]], ["control", "candidate"])
        self.assertEqual(exp["arms"][0]["status"], "complete")
        self.assertEqual(exp["arms"][1]["status"], "running")
        self.assertEqual([x["file"] for x in exp["correctness"]["exits"]], ["M9002_main_control_exit.json"])
        self.assertEqual(exp["correctness"]["exits"][0]["summary"]["exit_code"], 0)
        self.assertEqual(exp["correctness"]["audits"][0]["summary"]["stage"], "integrity_pass")
        self.assertEqual(exp["correctness"]["failures"], [])

    def test_experiment_collector_db_error_preserves_last_snapshot(self):
        d = mk_temp(); entries_dir = d / "experiments"; entries_dir.mkdir()
        (entries_dir / "M9003_main_control_progress.jsonl").write_text(
            json.dumps({"record_type": "panel_start", "experiment_id": "M9003_main_control", "games": 1}) + "\n",
            encoding="utf-8")
        job = {"id": "sh_2", "session_id": "s", "kind": "shell", "title": "job", "status": "running",
               "output_preview": None, "error_preview": None, "time_created": 1000, "time_updated": 2000,
               "command_full": "python scripts\\m9003_panel_tools.py run main control"}
        cfg = collectors.ServiceConfig(); cfg.root = d
        coll = collectors.ExperimentCollector(cfg, collectors.DirCache(entries_dir, ttl=0), collectors.JsonFileCache(ttl=0))
        coll._jobs = lambda sid: ([job], None)
        coll._recent_records = lambda: ([], [])
        coll._checkpoint_text = lambda: "**Git HEAD:** abc1234; **Objective:** synthetic"
        coll._git_head = lambda: "abc1234"
        coll._find_prereg = lambda base, entries: None
        coll.run_collect()
        self.assertTrue(coll.health()["healthy"], coll.health())
        self.assertEqual(coll.get_data()["active_experiments"][0]["id"], "M9003")
        coll._jobs = lambda sid: ([], "OperationalError: database is locked")
        kept = coll.run_collect()
        self.assertFalse(coll.health()["healthy"])
        self.assertIn("database is locked", coll.health()["error"])
        self.assertEqual(kept["active_experiments"][0]["id"], "M9003")

    def test_history_latest_pending_stale_and_missing(self):
        d = mk_temp(); research = d / "research"; research.mkdir(); vault = d / "vault"; vault.mkdir()
        expfile = research / "EXPERIMENTS.jsonl"
        expfile.write_text(
            json.dumps({"experiment": "M9001", "date": "2026-01-01", "hypothesis": "A", "config": "20 clusters, 40 games/arm; MockOpp v1", "metrics": {"delta_mp": 0.1, "mp_ci95": [0.01, 0.2]}, "outcome": "accepted"}) + "\n" +
            json.dumps({"experiment": "M9002", "date": "2026-01-02", "hypothesis": "B", "config": "20 clusters, 40 games/arm; MockOpp v2", "metrics": {}, "outcome": None}) + "\n",
            encoding="utf-8")
        closeout = vault / "M9003_closeout.md"
        closeout.write_text("\ufeff# M9003 closeout - infrastructure failure\n\n**CLOSED / INFRASTRUCTURE FAILURE / NO STRENGTH INFERENCE.**\n", encoding="utf-8")
        cp = research / "SESSION_CHECKPOINT.md"; cp.write_text("**Baseline champion:** synthetic baseline\n**Next action:** synthetic next\n", encoding="utf-8")
        neg = research / "NEGATIVE_RESULTS.md"; neg.write_text("failed idea\n", encoding="utf-8")
        backlog = vault / "HYPOTHESIS_BACKLOG.md"; backlog.write_text("## Idea A\n## Idea B\n", encoding="utf-8")
        with mock.patch.object(collectors, "EXPERIMENTS_JSONL", expfile), mock.patch.object(collectors, "CHECKPOINT", cp), \
             mock.patch.object(collectors, "CHAMPION_REGISTRY", vault / "missing.md"), mock.patch.object(collectors, "HISTORY_BACKLOG", backlog), \
             mock.patch.object(collectors, "NEGATIVE_RESULTS", neg):
            h = collectors.HistoryCollector(collectors.JsonFileCache(ttl=0), collectors.DirCache(vault, ttl=0)).collect()
        self.assertEqual(h["latest_completed"]["id"], "M9003"); self.assertEqual(h["latest_completed"]["outcome_class"], "Failed")
        self.assertEqual(len(h["experiments"]), 3)
        self.assertIn("synthetic baseline", h["baseline_champion"])
        self.assertGreaterEqual(len(h["config_groups"]), 2)
        # missing files should not crash
        with mock.patch.object(collectors, "EXPERIMENTS_JSONL", d / "nope.jsonl"), mock.patch.object(collectors, "CHECKPOINT", d / "nope.md"), \
             mock.patch.object(collectors, "CHAMPION_REGISTRY", d / "nope2.md"), mock.patch.object(collectors, "HISTORY_BACKLOG", d / "nope3.md"), \
             mock.patch.object(collectors, "NEGATIVE_RESULTS", d / "nope4.md"):
            h2 = collectors.HistoryCollector(collectors.JsonFileCache(ttl=0), collectors.DirCache(vault, ttl=0)).collect()
        self.assertEqual([x["id"] for x in h2["experiments"]], ["M9003"]); self.assertEqual(h2["latest_completed"]["id"], "M9003")

    def test_history_accepts_experiment_id_alias_record(self):
        d = mk_temp(); research = d / "research"; research.mkdir(); vault = d / "vault"; vault.mkdir()
        expfile = research / "EXPERIMENTS.jsonl"
        expfile.write_text(json.dumps({"experiment_id": "M9010", "date": "2026-01-03", "hypothesis": "Alias", "outcome": "inconclusive"}) + "\n", encoding="utf-8")
        with mock.patch.object(collectors, "EXPERIMENTS_JSONL", expfile), mock.patch.object(collectors, "CHECKPOINT", d / "none.md"), \
             mock.patch.object(collectors, "CHAMPION_REGISTRY", d / "none2.md"), mock.patch.object(collectors, "HISTORY_BACKLOG", d / "none3.md"), \
             mock.patch.object(collectors, "NEGATIVE_RESULTS", d / "none4.md"):
            h = collectors.HistoryCollector(collectors.JsonFileCache(ttl=0), collectors.DirCache(vault, ttl=0)).collect()
        self.assertEqual([x["id"] for x in h["experiments"]], ["M9010"])
        self.assertEqual(h["latest_completed"]["outcome_class"], "Inconclusive")

    def test_dashboard_workers_isolate_slow_collector(self):
        class Slow(collectors.BaseCollector):
            def __init__(self):
                super().__init__("slow", interval=0.05, stale_after_s=5)
                self.calls = 0
                self.entered = threading.Event()
                self.release = threading.Event()

            def collect(self):
                self.calls += 1
                if self.calls >= 2:
                    self.entered.set()
                    self.release.wait(3)
                return {"calls": self.calls}

        class Fast(collectors.BaseCollector):
            def __init__(self):
                super().__init__("fast", interval=0.05, stale_after_s=5)
                self.calls = 0

            def collect(self):
                self.calls += 1
                return {"calls": self.calls}

        slow, fast = Slow(), Fast()
        svc = collectors.DashboardService.__new__(collectors.DashboardService)
        svc.collectors = {"slow": slow, "fast": fast}
        svc._stop = threading.Event()
        svc._workers = []
        try:
            svc.start()
            self.assertTrue(slow.entered.wait(2.0), "slow collector did not enter second call")
            deadline = time.time() + 2.0
            while fast.calls < 4 and time.time() < deadline:
                time.sleep(0.02)
            self.assertGreaterEqual(fast.calls, 4, "fast collector was blocked by slow collector")
        finally:
            slow.release.set()
            svc.stop()
            for t in svc._workers:
                t.join(timeout=1.0)

    def test_stale_collector_preserves_last_data_and_flags_error(self):
        class Dummy(collectors.BaseCollector):
            def __init__(self):
                super().__init__("dummy", interval=1, stale_after_s=1)
                self.fail = False
            def collect(self):
                if self.fail:
                    raise RuntimeError("temporary failure")
                return {"value": 42}
        c = Dummy(); c.run_collect(); self.assertEqual(c.get_data()["value"], 42); self.assertTrue(c.health()["healthy"])
        c.fail = True; c.run_collect(); self.assertEqual(c.get_data()["value"], 42)
        h = c.health(); self.assertFalse(h["healthy"]); self.assertIn("temporary failure", h["error"]); self.assertTrue(h["stale"])
        c.fail = False; c.run_collect(); self.assertTrue(c.health()["healthy"])

    def test_supervisor_missing_state_marks_error(self):
        sc = collectors.SupervisorCollector(); d = mk_temp()
        sc.state_path = d / "missing.json"; sc.log_path = d / "missing.log"
        sc.run_collect(); self.assertFalse(sc.health()["healthy"]); self.assertIn("missing", sc.health()["error"].lower())

    def test_allowance_projection_and_semantics(self):
        # synthetic projection helper via temp history file
        d = mk_temp(); hist = d / "allowance_history.jsonl"
        now = int(time.time() * 1000)
        hist.write_text("\n".join(json.dumps({"timestamp_ms": now - 3600_000, "go": {"rolling": {"percent": 10}, "weekly": {"percent": 2}, "monthly": {"percent": 1}}}) for _ in [0]) + "\n" +
                        "{broken partial write\n" +
                        json.dumps({"timestamp_ms": now, "go": {"rolling": {"percent": 12}, "weekly": {"percent": 3}, "monthly": {"percent": 1}}}) + "\n", encoding="utf-8")
        ac = collectors.AllowanceCollector(collectors.ServiceConfig())
        with mock.patch.object(collectors, "ALLOWANCE_HISTORY", hist):
            p = ac._project({"rolling": {"percent": 12}, "weekly": {"percent": 3}, "monthly": {"percent": 1}})
        self.assertAlmostEqual(p["rolling"]["rate_pct_per_hour"], 2.0, places=2); self.assertEqual(p["monthly"]["eta_hours_to_100"], None)


class FoundationObservabilityTests(unittest.TestCase):
    def test_collector_unavailable_and_wrapped_fixture(self):
        root = mk_temp()
        missing = collectors.FoundationHealthCollector(root).collect()
        self.assertFalse(missing["available"])
        self.assertIn("foundation_guard.py missing", missing["reason"])
        fdir = root / "docs" / "research" / "foundation"
        fdir.mkdir(parents=True)
        (fdir / "foundation_guard.py").write_text(
            "def compute_health(root, check_identity=False):\n"
            "    return {'schema': 'fixture', 'counts': {'verified': 1, 'failed': 0},\n"
            "            'items': [], 'subsystems': [], 'roi': {}, 'root': str(root),\n"
            "            'check_identity': check_identity}\n",
            encoding="utf-8")
        data = collectors.FoundationHealthCollector(root).collect()
        self.assertTrue(data["available"])
        self.assertTrue(data["check_identity"])
        self.assertEqual(Path(data["root"]), root.resolve())
        self.assertEqual(data["counts"]["verified"], 1)
        self.assertTrue(data["collected_at"])

    def test_snapshot_surfaces_foundation_status_and_alerts(self):
        class FakeCollector:
            def __init__(self, data):
                self._data = data
                self.interval = 60
            def get_data(self):
                return self._data
            def health(self):
                return {"healthy": True, "stale": False, "age_seconds": 0, "error": None}
        class FakeCfg:
            host = "127.0.0.1"
            port = 1
            db = "fixture.sqlite"
            def main_session_id(self):
                return ("sid_fixture", "fixture")
        foundation = {
            "available": True,
            "counts": {"verified": 0, "failed": 1, "unknown": 1, "stale": 0, "not_applicable": 0},
            "production_release_blockers": ["FOUND-INFO-01", "FOUND-ATOM-02"],
            "identity_drift": {"ok": False, "status": "drift", "changed_components": ["source"]},
            "items": [
                {"id": "FOUND-INFO-01", "foundation_status": "failed"},
                {"id": "FOUND-ATOM-02", "foundation_status": "unknown"},
            ],
            "subsystems": [],
            "roi": {"registered_experiments": 16},
        }
        data = {
            "runtime": {}, "context": {}, "allowance": {}, "processes": {"processes": []},
            "experiments": {"active_experiments": [], "between_experiments": True, "checkpoint": {}},
            "supervisor": {"state": "ACTIVE_RESEARCH", "healthy": True}, "history": {},
            "efficiency": {}, "foundation": foundation,
        }
        svc = collectors.DashboardService.__new__(collectors.DashboardService)
        svc.cfg = FakeCfg()
        svc.collectors = {name: FakeCollector(value) for name, value in data.items()}
        svc.started_at = time.time()
        svc.last_snapshot_ms = None
        svc._file_mtime_ms = lambda p: None
        snap = svc.snapshot()
        self.assertEqual(snap["foundation"]["production_release_blockers"], ["FOUND-INFO-01", "FOUND-ATOM-02"])
        alerts = {(a["kind"], a["severity"]) for a in snap["alerts"]}
        self.assertIn(("foundation_blockers", "warn"), alerts)
        self.assertIn(("foundation_identity", "warn"), alerts)
        self.assertIn(("foundation_failed", "bad"), alerts)
        failed_alert = next(a for a in snap["alerts"] if a["kind"] == "foundation_failed")
        self.assertIn("FOUND-INFO-01", failed_alert["message"])
        self.assertIn("foundation", snap["provenance"]["sources"])

    def test_foundation_ui_single_page_and_status_labels(self):
        index = (OBS / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="content"', index)
        self.assertIn('data-view="tree"', index)
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        for token in ("renderFoundation", "foundationTone", "Foundation health unavailable",
                      "no composite score", "verified", "failed", "unknown", "stale", "not_applicable",
                      "renderOverview", "renderEfficiency", "renderSystem", "renderTreeView", "renderTreeList"):
            self.assertIn(token, app)
        for token in ("Context & allowance", "Git synchronization", "Experiment tree", "Dependency chain", "most recently updated first", "fail @ T${n.tier}"):
            self.assertIn(token, app)
        self.assertNotIn("Data sources & provenance", app)
        self.assertNotIn("Collector health & freshness", app)


class ResponsiveTests(unittest.TestCase):
    def test_narrow_viewport_css_tokens(self):
        css = (OBS / "static" / "styles.css").read_text(encoding="utf-8")
        for token in ("@media (max-width: 900px)", "@media (max-width: 600px)",
                      "@media (max-width: 700px)", "grid-template-columns: repeat(2, minmax(0, 1fr))",
                      "grid-template-columns: 1fr; }", "max-height: 70vh",
                      "input[type=\"search\"] { min-width: 0; }"):
            self.assertIn(token, css)
        near_900 = css[css.index("@media (max-width: 900px)"):]
        self.assertIn(".tree-detail { position: static; max-height: none; }", near_900)


class TrendsAndPolishTests(unittest.TestCase):
    def test_sparkline_modal_find_wrap_and_a11y_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        css = (OBS / "static" / "styles.css").read_text(encoding="utf-8")
        index = (OBS / "static" / "index.html").read_text(encoding="utf-8")
        for token in ("sparkline", "kpiSpark", "recordTrends", "trends: { context: []",
                      "since load", "trend pending", "renderModalBody", "modalMarks",
                      "stepModalFind", "artifact-hit", "modalWrap", "skeleton-line",
                      "efficiency-tokens"):
            self.assertIn(token, app)
        for token in ('id="modal-find"', 'id="modal-find-prev"', 'id="modal-wrap"',
                      'aria-pressed="true"', 'aria-live="polite"'):
            self.assertIn(token, index)
        for token in (".sparkline", ".modal-tools", "mark.artifact-hit.current",
                      ".artifact-body.nowrap", ".skeleton-line", "@keyframes skeleton-pulse",
                      ":focus-visible", "prefers-reduced-motion", "#aeb8c6"):
            self.assertIn(token, css)


class TreeListUsabilityTests(unittest.TestCase):
    def test_tabs_facets_sort_highlight_keyboard_and_paging_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        css = (OBS / "static" / "styles.css").read_text(encoding="utf-8")
        index = (OBS / "static" / "index.html").read_text(encoding="utf-8")
        for token in ("renderStatusStrip", "role=\"tablist\"", "role=\"tab\"",
                      "aria-selected", "tabIndex = on ? 0 : -1", "ArrowRight"):
            self.assertIn(token, index + app)
        for token in ("treeStatusFilter", "treeAreaFilter", "treeSortKey", "treeListLimit",
                      "facet-chip", "facetRow", "aria-pressed", "highlightedText", "search-hit",
                      "resetTreeListScroll", "Show more", "aria-sort", "sort-btn",
                      "treeId: id", "focusTreeRowById", "aria-expanded", "ArrowDown", "ArrowLeft"):
            self.assertIn(token, app)
        # Default remains most-recent-first.
        self.assertIn("most recently updated first", app)
        self.assertIn("treeSortKey: 'updated_at', treeSortDir: -1", app)
        for token in (".facet-row", "mark.search-hit", ".sort-btn", ".tree-list-more",
                      ".tree-row:focus-visible", "340px"):
            self.assertIn(token, css)
        self.assertNotIn("290px", css)


class HomeHierarchyTests(unittest.TestCase):
    def test_status_strip_and_sticky_section_nav_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        css = (OBS / "static" / "styles.css").read_text(encoding="utf-8")
        for token in ("renderStatusStrip", "renderSectionNav", "kpiItem", "ATTENTION: ",
                      "section-overview", "section-efficiency", "section-system",
                      "At a glance", "Home sections"):
            self.assertIn(token, app)
        for token in (".status-strip", ".kpi.attention", ".section-nav", "position: sticky"):
            self.assertIn(token, css)


class ScrollPreservationTests(unittest.TestCase):
    def test_render_preserves_window_and_tree_pane_scroll_on_refresh(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        for token in ("captureScrollPositions", "restoreScrollPositions",
                      "PRESERVED_SCROLL_SELECTORS", "#tree-outline-scroll",
                      "#tree-list-scroll", ".tree-detail", "window.scrollTo",
                      "window.scrollY", "tree-list-scroll"):
            self.assertIn(token, app)
        # Scroll must be captured before #content is cleared and restored after rebuild.
        self.assertLess(app.index("const savedScroll = captureScrollPositions(contentNode);"),
                        app.index("clear(contentNode);"))
        self.assertIn("restoreScrollPositions(contentNode, savedScroll)", app)


class TreeStatusLabelTests(unittest.TestCase):
    def test_blocked_tier0_failure_registers_fail_at_t0(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        status_order_line = next(line for line in app.splitlines() if "const statusOrder" in line)
        self.assertIn("'fail @ T0'", status_order_line)
        self.assertIn("'blocked (fail @ T0)'", status_order_line)
        # Behavioral check: execute the extracted treeStatusLabel under Node.
        start = app.index("function treeStatusLabel(n) {")
        brace = app.index("{", start)
        depth = 0
        end = None
        for i in range(brace, len(app)):
            if app[i] == "{":
                depth += 1
            elif app[i] == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        self.assertIsNotNone(end)
        cases = [
            # A117 pattern: Tier 0 census ran and missed its frozen trigger.
            ({"status": "blocked", "tier": None,
              "summary": "Tier 0 only (tiered protocol; no Tier 1). Fresh 1000-game census: "
                         "5/1000 vs >=20 trigger. Decision blocked_tier0_opportunity_infeasible "
                         "per frozen trigger; branch stopped."},
             "blocked (fail @ T0)"),
            # Other blocked nodes must stay plain blocked.
            ({"status": "blocked", "tier": None,
              "summary": "Full-panel feasibility blocked; transfer F undefined (0/0), not a fail."},
             "blocked"),
            ({"status": "blocked", "tier": None,
              "summary": "Blocked by parent gate: persistence gate failed at census. No execution."},
             "blocked"),
            # Pre-run stops stay stopped (pre-run).
            ({"status": "stopped", "tier": None, "summary": "Stopped pre-run; no new panel."},
             "stopped (pre-run)"),
            # Tiered fails, including a numeric Tier 0.
            ({"status": "fail", "tier": 0, "summary": ""}, "fail @ T0"),
            ({"status": "fail", "tier": 2, "summary": ""}, "fail @ T2"),
            ({"status": "fail", "tier": None, "summary": "prune_tier1 screen failed"}, "fail @ T1"),
            ({"status": "running", "tier": None, "summary": ""}, "running"),
        ]
        harness = (app[start:end] + "\nconst cases = " + json.dumps(cases) + ";\n"
                   "for (const [input, expected] of cases) {\n"
                   "  const got = treeStatusLabel(input);\n"
                   "  if (got !== expected) { console.error(JSON.stringify({input, expected, got})); process.exit(1); }\n"
                   "}\nconsole.log('ok');\n")
        script = mk_temp() / "tree_status_label_harness.js"
        script.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(["node", str(script)], capture_output=True, text=True, timeout=15)
        except FileNotFoundError:
            self.skipTest("node not available for JS behavioral test")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("ok", proc.stdout)


class GitSyncObservabilityTests(unittest.TestCase):
    def test_collector_reads_state_missing_and_overdue(self):
        d = mk_temp()
        missing = collectors.GitSyncCollector(d / "state.json").collect()
        self.assertFalse(missing["available"])
        now_ms = int(time.time() * 1000)
        p = d / "state.json"
        p.write_text(json.dumps({
            "schema": "mitsake-git-sync-state/v1", "status": "pushed", "branch": "main",
            "remote": "origin", "local_head": "a" * 40, "remote_head": "a" * 40,
            "ahead_count": 0, "halted": False, "last_attempt_at_ms": now_ms,
            "consecutive_failures": 0, "last_pushed_commits": ["a" * 40],
        }), encoding="utf-8")
        data = collectors.GitSyncCollector(p).collect()
        self.assertTrue(data["available"])
        self.assertEqual(data["status"], "pushed")
        self.assertFalse(data["overdue"])
        self.assertEqual(data["last_attempt_age_seconds"], 0.0)
        p.write_text(json.dumps({
            "schema": "mitsake-git-sync-state/v1", "status": "up_to_date", "branch": "main",
            "halted": False, "last_attempt_at_ms": now_ms - 5000 * 1000,
        }), encoding="utf-8")
        old = collectors.GitSyncCollector(p).collect()
        self.assertTrue(old["overdue"])
        self.assertGreater(old["last_attempt_age_seconds"], 4000)

    def test_collector_marks_pending_next_sync_when_local_head_changed(self):
        d = mk_temp()
        now_ms = int(time.time() * 1000)
        p = d / "state.json"
        p.write_text(json.dumps({
            "schema": "mitsake-git-sync-state/v1", "status": "up_to_date", "branch": "develop",
            "local_head": "a" * 40, "remote_head": "a" * 40, "ahead_count": 0,
            "halted": False, "last_attempt_at_ms": now_ms,
        }), encoding="utf-8")
        calls = []
        def fake_git(args):
            calls.append(args)
            if args[:2] == ["rev-parse", "--abbrev-ref"]:
                return 0, "develop", ""
            if args == ["rev-parse", "HEAD"]:
                return 0, "b" * 40, ""
            if args[:2] == ["rev-list", "--count"]:
                return 0, "2", ""
            return 1, "", "unexpected"
        data = collectors.GitSyncCollector(p, git_runner=fake_git).collect()
        self.assertTrue(data["available"])
        self.assertEqual(data["status"], "up_to_date")
        self.assertEqual(data["effective_status"], "pending_next_sync")
        self.assertTrue(data["local_head_changed_since_sync"])
        self.assertEqual(data["current_local_head"], "b" * 40)
        self.assertEqual(data["unpushed_since_last_sync"], 2)
        self.assertEqual(len(calls), 3)

    def test_collector_marks_branch_changed_since_sync(self):
        d = mk_temp()
        now_ms = int(time.time() * 1000)
        p = d / "state.json"
        p.write_text(json.dumps({
            "schema": "mitsake-git-sync-state/v1", "status": "up_to_date", "branch": "develop",
            "local_head": "a" * 40, "remote_head": "a" * 40, "ahead_count": 0,
            "halted": False, "last_attempt_at_ms": now_ms,
        }), encoding="utf-8")

        def fake_git(args):
            if args[:2] == ["rev-parse", "--abbrev-ref"]:
                return 0, "harness/branch-test", ""
            if args == ["rev-parse", "HEAD"]:
                return 0, "a" * 40, ""
            return 1, "", "unexpected"

        data = collectors.GitSyncCollector(p, git_runner=fake_git).collect()
        self.assertTrue(data["branch_changed_since_sync"])
        self.assertFalse(data["local_head_changed_since_sync"])
        self.assertEqual(data["current_branch"], "harness/branch-test")
        self.assertEqual(data["effective_status"], "branch_changed_since_sync")

    def test_snapshot_surfaces_git_sync_blocked_error_and_stale_alerts(self):
        class FakeCollector:
            def __init__(self, data):
                self._data = data
                self.interval = 60
            def get_data(self):
                return self._data
            def health(self):
                return {"healthy": True, "stale": False, "age_seconds": 0, "error": None}
        class FakeCfg:
            host = "127.0.0.1"
            port = 1
            db = "fixture.sqlite"
            def main_session_id(self):
                return ("sid_fixture", "fixture")

        def snap_for(git_sync):
            data = {
                "runtime": {}, "context": {}, "allowance": {}, "processes": {"processes": []},
                "experiments": {"active_experiments": [], "between_experiments": True, "checkpoint": {}},
                "supervisor": {"state": "ACTIVE_RESEARCH", "healthy": True}, "history": {},
                "efficiency": {}, "foundation": {}, "git_sync": git_sync,
            }
            svc = collectors.DashboardService.__new__(collectors.DashboardService)
            svc.cfg = FakeCfg()
            svc.collectors = {name: FakeCollector(value) for name, value in data.items()}
            svc.started_at = time.time()
            svc.last_snapshot_ms = None
            svc._file_mtime_ms = lambda p: None
            return svc.snapshot()

        blocked = snap_for({"available": True, "status": "blocked", "halted": True,
                            "stop_reason": "policy_violation", "last_error": "bad message",
                            "branch": "main", "branch_role": "protected_integration",
                            "protected_branches": ["main"],
                            "state_path": "fixture/state.json", "overdue": False,
                            "consecutive_failures": 1})
        alerts = {(a["kind"], a["severity"]) for a in blocked["alerts"]}
        self.assertIn(("git_sync_blocked", "bad"), alerts)
        self.assertEqual(blocked["git_sync"]["stop_reason"], "policy_violation")
        self.assertIn("git_sync", blocked["provenance"]["sources"])

        err = snap_for({"available": True, "status": "error", "halted": False,
                        "stop_reason": "transient_network_error", "last_error": "timeout",
                        "state_path": "fixture/state.json", "overdue": True,
                        "consecutive_failures": 2})
        alerts = {(a["kind"], a["severity"]) for a in err["alerts"]}
        self.assertIn(("git_sync_error", "warn"), alerts)
        self.assertIn(("git_sync_stale", "warn"), alerts)

        unavailable = snap_for({"available": False, "reason": "state missing",
                                "state_path": "fixture/state.json"})
        alerts = {(a["kind"], a["severity"]) for a in unavailable["alerts"]}
        self.assertIn(("git_sync_unavailable", "warn"), alerts)

        branch = snap_for({"available": True, "status": "up_to_date", "effective_status": "branch_changed_since_sync",
                           "branch": "develop", "current_branch": "harness/branch-test",
                           "branch_changed_since_sync": True, "overdue": False,
                           "state_path": "fixture/state.json", "consecutive_failures": 0})
        alerts = {(a["kind"], a["severity"]) for a in branch["alerts"]}
        self.assertIn(("git_sync_branch_changed", "warn"), alerts)

    def test_git_sync_ui_rendering_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        for token in ("renderGitSync", "gitSyncTone", "Git synchronization",
                      "Git sync state unavailable", "Last pushed commits", "Policy violations",
                      "Branch role", "Protected integration branches",
                      "never main; allow develop, harness/*, explicitly designated research/*",
                      "pending_next_sync", "Current local branch/HEAD",
                      "Unpushed commits since last sync"):
            self.assertIn(token, app)
        self.assertIn("renderGitSync()", app)


class SnapshotRobustnessTests(unittest.TestCase):
    @staticmethod
    def _snap(overrides=None):
        class FakeCollector:
            def __init__(self, data):
                self._data = data
                self.interval = 60

            def get_data(self):
                return self._data

            def health(self):
                return {"healthy": True, "stale": False, "age_seconds": 0, "error": None}

        class FakeCfg:
            host = "127.0.0.1"
            port = 1
            db = "fixture.sqlite"

            def main_session_id(self):
                return ("sid_fixture", "fixture")

        data = {
            "runtime": {"api": {"ok": True, "error": None}, "db": {}, "goal": {}},
            "context": {}, "allowance": {}, "processes": {"processes": []},
            "experiments": {"active_experiments": [], "between_experiments": True, "checkpoint": {}},
            "supervisor": {"state": "ACTIVE_RESEARCH", "healthy": True},
            "history": {}, "efficiency": {}, "foundation": {},
            "git_sync": {"available": True, "status": "up_to_date", "effective_status": "up_to_date",
                         "overdue": False, "state_path": "fixture/state.json"},
        }
        if overrides:
            data.update(overrides)
        svc = collectors.DashboardService.__new__(collectors.DashboardService)
        svc.cfg = FakeCfg()
        svc.collectors = {name: FakeCollector(value) for name, value in data.items()}
        svc.started_at = time.time()
        svc.last_snapshot_ms = None
        svc._file_mtime_ms = lambda p: None
        return svc.snapshot()

    def test_snapshot_surfaces_progress_parse_and_integrity_failures(self):
        exp = {
            "id": "M9001", "title": "Synthetic", "stage": "control: 1/2 (running)",
            "jobs": [{"id": "sh_fixture"}], "processes": [{"pid": 1}],
            "arms": [{"arm": "control", "status": "running",
                      "progress": {"malformed_lines": 2, "completed": 1, "expected": 2}, "mtime_ms": 123}],
            "progress": {"stale": False},
            "correctness": {"audits": [], "exits": [],
                            "failures": [{"file": "M9001_audit.json", "reasons": ["stage=integrity_fail"]}]},
        }
        snap = self._snap({"experiments": {"active_experiments": [exp], "between_experiments": False, "checkpoint": {}}})
        alerts = {(a["kind"], a["severity"]): a["message"] for a in snap["alerts"]}
        self.assertIn(("progress_parse_issue", "warn"), alerts)
        self.assertIn("2 malformed", alerts[("progress_parse_issue", "warn")])
        self.assertIn(("experiment_integrity", "bad"), alerts)
        self.assertIn("M9001_audit.json", alerts[("experiment_integrity", "bad")])
        self.assertNotIn("between_experiments", {a["kind"] for a in snap["alerts"]})

    def test_snapshot_does_not_claim_between_experiments_when_data_missing(self):
        snap = self._snap({"experiments": {}})
        self.assertFalse(snap["between_experiments"])
        self.assertNotIn("between_experiments", {a["kind"] for a in snap["alerts"]})

    def test_snapshot_surfaces_runtime_db_error(self):
        snap = self._snap({"runtime": {"api": {"ok": True, "error": None},
                                       "db": {"error": "OperationalError: database is locked"},
                                       "goal": {"error": None}}})
        alerts = {(a["kind"], a["severity"]): a["message"] for a in snap["alerts"]}
        self.assertIn(("opencode_db", "bad"), alerts)
        self.assertIn("database is locked", alerts[("opencode_db", "bad")])


class SecurityAndHttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class FakeService:
            def snapshot(self):
                return {
                    "schema": "test", "generated_at": parsed_iso(), "generated_ms": int(time.time() * 1000),
                    "service": {"uptime_seconds": 1, "host": "127.0.0.1", "port": 0, "read_only": True, "refresh_intervals": {}},
                    "collectors": {"runtime": {"healthy": True, "stale": False, "age_seconds": 1, "error": None}},
                    "main": {"title": "Synthetic Test", "operational_state": "ACTIVE_RESEARCH"},
                    "current_experiments": [], "between_experiments": True, "latest_completed": None,
                    "history": {"experiments": [], "parse_issues": []}, "efficiency": {}, "alerts": [], "known_gaps": [],
                }
            def stop(self): pass
        cls.temp_dir = mk_temp()
        cls.fake = FakeService()
        cls.httpd = dash_server.DashboardHTTPServer(("127.0.0.1", 0), dash_server.Handler, cls.fake, collectors.ServiceConfig())
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True); cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown(); cls.httpd.server_close()

    def req(self, path, method="GET", data=None):
        r = urllib.request.Request(self.base + path, method=method, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=5) as resp:
                return resp.status, dict(resp.headers), resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8")
            e.close()
            return e.code, dict(e.headers), body

    def test_health_snapshot_headers_static(self):
        st, hd, body = self.req("/api/health"); self.assertEqual(st, 200); self.assertEqual(json.loads(body)["status"], "ok")
        st, hd, body = self.req("/api/snapshot"); self.assertEqual(st, 200); self.assertEqual(json.loads(body)["main"]["title"], "Synthetic Test")
        self.assertIn("no-store", hd.get("Cache-Control", "")); self.assertIn("Content-Security-Policy", hd)
        st, hd, body = self.req("/"); self.assertEqual(st, 200); self.assertIn("Mitsake Research Observatory", body)
        st, hd, body = self.req("/styles.css"); self.assertEqual(st, 200)
        st, hd, body = self.req("/app.js"); self.assertEqual(st, 200); self.assertIn("/api/snapshot", body)

    def test_read_only_methods_and_artifact_restrictions(self):
        for m in ("POST", "PUT", "DELETE", "PATCH"):
            st, hd, body = self.req("/api/snapshot", method=m, data=b"{}")
            self.assertEqual(st, 405, m)
        # path traversal / outside roots blocked
        for p in ("/api/artifact?path=../etc/passwd", "/api/artifact?path=C:/Windows/win.ini", "/api/artifact?path=observability/server.py"):
            st, hd, body = self.req(p); self.assertIn(st, (400, 403, 404), p)
        # allowed root artifact endpoint works on a synthetic file under docs/research? Use real small docs/research file read-only (safe)
        st, hd, body = self.req("/api/artifact?path=" + urllib.parse.quote("docs/research/README.md"))
        self.assertEqual(st, 200); artifact = json.loads(body)
        self.assertIn("content", artifact); self.assertIn("\n", artifact["content"])

    def test_collector_endpoints_and_404(self):
        st, hd, body = self.req("/api/collectors"); self.assertEqual(st, 200)
        st, hd, body = self.req("/api/experiments"); self.assertEqual(st, 200)
        st, hd, body = self.req("/api/tree"); self.assertEqual(st, 200)
        tree = json.loads(body)
        self.assertIn("nodes", tree); self.assertIn(tree.get("root"), tree["nodes"])
        self.assertTrue(any("updated_at" in n and "parent" in n for n in tree["nodes"].values()))
        st, hd, body = self.req("/api/experiment/nope"); self.assertEqual(st, 404)
        st, hd, body = self.req("/nope"); self.assertEqual(st, 404)

    def test_head_requests_have_no_body_and_keepalive_get_works(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request("HEAD", "/api/health")
            r = conn.getresponse(); body = r.read()
            self.assertEqual(r.status, 200); self.assertEqual(body, b"")
            self.assertGreater(int(r.getheader("Content-Length") or 0), 0)
            conn.request("GET", "/api/health")
            r2 = conn.getresponse(); body2 = r2.read()
            self.assertEqual(r2.status, 200); self.assertEqual(json.loads(body2)["status"], "ok")
            conn.request("HEAD", "/")
            r3 = conn.getresponse(); self.assertEqual(r3.status, 200); self.assertEqual(r3.read(), b"")
            conn.request("GET", "/")
            r4 = conn.getresponse(); body4 = r4.read()
            self.assertEqual(r4.status, 200); self.assertIn(b"Mitsake Research Observatory", body4)
        finally:
            conn.close()


class ControlActionTests(unittest.TestCase):
    class FakeConfig:
        def __init__(self, goal_status="paused"):
            self.calls = []
            self.goal_status = goal_status
        def main_session_id(self):
            return ("ses_ctrl", "test")
        def api_request(self, method, path, body=None, timeout=10):
            self.calls.append((method, path, body))
            if method == "GET" and path.startswith("/api/experimental/job"):
                return 200, {"data": [{"id": "job1"}]}
            if method == "GET" and path.endswith("/inbox"):
                return 200, {"data": [{"id": "msg1"}]}
            if path.startswith("/api/experimental/job/"):
                return 204, None
            if "/inbox/" in path:
                return 204, None
            if method == "POST" and "/interrupt" in path:
                return 200, {"interrupted": True}
            if method == "POST" and path.endswith("/command"):
                return 204, None
            return 404, {"error": "unexpected"}

    def _setup(self, goal_status):
        d = mk_temp()
        control = d / "USER_CONTROL.json"
        cfg = self.FakeConfig(goal_status)
        snap = {"main": {"session_id": "ses_ctrl", "goal_status": goal_status}}
        return control, cfg, snap

    def test_all_go_resumes_user_stopped_goal(self):
        control, cfg, snap = self._setup("paused")
        control.write_text(json.dumps({"status": "stopped", "reason": "dashboard stop"}), encoding="utf-8")
        result = dash_server.apply_control_action(cfg, snap, "all_go", control_path=control)
        self.assertEqual(json.loads(control.read_text())["status"], "active")
        self.assertTrue(result["ok"])
        self.assertIn(("POST", "/api/session/ses_ctrl/command", {"name": "goal", "text": "resume"}), cfg.calls)

    def test_all_go_resumes_paused_goal_even_when_control_was_active(self):
        control, cfg, snap = self._setup("paused")
        control.write_text(json.dumps({"status": "active", "reason": "previous migration"}), encoding="utf-8")
        result = dash_server.apply_control_action(cfg, snap, "all_go", control_path=control)
        self.assertEqual(json.loads(control.read_text())["status"], "active")
        self.assertIn(("POST", "/api/session/ses_ctrl/command", {"name": "goal", "text": "resume"}), cfg.calls)

    def test_finish_current_pauses_active_goal_without_cancel(self):
        control, cfg, snap = self._setup("active")
        result = dash_server.apply_control_action(cfg, snap, "finish_current", control_path=control)
        self.assertEqual(json.loads(control.read_text())["status"], "finish_current")
        self.assertIn(("POST", "/api/session/ses_ctrl/command", {"name": "goal", "text": "pause"}), cfg.calls)
        self.assertFalse(any("interrupt" in p or "cancel" in p for _, p, _ in cfg.calls))
        self.assertEqual(result["effects"]["jobs_cancelled"], [])

    def test_stop_all_interrupts_cancels_and_pauses(self):
        control, cfg, snap = self._setup("active")
        result = dash_server.apply_control_action(cfg, snap, "stop_all", control_path=control)
        self.assertEqual(json.loads(control.read_text())["status"], "stopped")
        paths = [(m, p) for m, p, _ in cfg.calls]
        self.assertIn(("POST", "/api/session/ses_ctrl/interrupt?resume=false"), paths)
        self.assertIn(("GET", "/api/experimental/job?sessionID=ses_ctrl&status=running"), paths)
        self.assertIn(("POST", "/api/experimental/job/job1/cancel?quiet=true"), paths)
        self.assertIn(("DELETE", "/api/session/ses_ctrl/inbox/msg1"), paths)
        self.assertIn(("POST", "/api/session/ses_ctrl/command", {"name": "goal", "text": "pause"}), cfg.calls)
        self.assertEqual(len(result["effects"]["jobs_cancelled"]), 1)
        self.assertEqual(len(result["effects"]["inbox_cancelled"]), 1)

    def test_invalid_action_rejected(self):
        control, cfg, snap = self._setup("paused")
        with self.assertRaises(ValueError):
            dash_server.apply_control_action(cfg, snap, "bogus", control_path=control)
        self.assertFalse(control.exists())


class ControlHttpTests(SecurityAndHttpTests):
    def test_control_endpoint_validation(self):
        st, _, body = self.req("/api/control", method="POST", data=b'{"action":"bogus"}')
        self.assertEqual(st, 400)
        self.assertIn("invalid_control_action", body)
        st, _, _ = self.req("/api/control", method="GET")
        self.assertEqual(st, 405)


def parsed_iso():
    import datetime as dt
    return dt.datetime.now(tz=dt.timezone.utc).isoformat()


class ProductionHardcodingTests(unittest.TestCase):
    def test_no_hardcoded_live_research_values_in_production_code(self):
        prod = [OBS / "parsers.py", OBS / "collectors.py", OBS / "server.py", OBS / "static" / "index.html", OBS / "static" / "app.js", OBS / "static" / "styles.css"]
        text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in prod if p.exists())
        for forbidden in ("M1468", "M1467", "ses_d4ffcf811ffexxDHtXQbn6hjwu", "24/7 Mitsake Development", "M1451"):
            self.assertNotIn(forbidden, text, f"hard-coded live value found: {forbidden}")
        # production JS must not use innerHTML with dynamic strings
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", app)

    def test_frontend_robustness_tokens(self):
        app = (OBS / "static" / "app.js").read_text(encoding="utf-8")
        for token in ("S.inFlight", "AbortController", "openDetails",
                      "setSelectionRange", "detailsBox", "branch_changed_since_sync"):
            self.assertIn(token, app)
        self.assertNotIn("exp.links.filter(x => x.path).slice(0, 5)", app)

    def test_frontend_js_syntax_if_node_available(self):
        try:
            r = subprocess.run(["node", "--check", str(OBS / "static" / "app.js")], capture_output=True, text=True, timeout=20)
        except FileNotFoundError:
            self.skipTest("node unavailable")
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
