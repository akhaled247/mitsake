#!/usr/bin/env python3
"""Isolated tests for the Astra -> DeepSeek orchestration bridge."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))
import orchestrate as orch  # noqa: E402


def make_root() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-orchestration-test-"))
    d = root / "docs" / "research" / "orchestration"
    d.mkdir(parents=True)
    (d / "roles.json").write_text(json.dumps({
        "orchestrator": {"name": "Astra", "session_id": "ses_astra_test"},
        "developer": {"name": "DeepSeek", "session_id": "ses_dev_test"},
    }), encoding="utf-8")
    return root


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = orch.main(argv)
    return rc, out.getvalue(), err.getvalue()


class OrchestrateTests(unittest.TestCase):
    def test_send_no_deliver_thread_and_pending(self):
        root = make_root()
        rc, out, err = run_cli(["--root", str(root), "send", "--thread", "T-1", "--text", "Investigate candidate X",
                                "--priority", "high", "--no-deliver", "--json"])
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertTrue(res["ok"] and res["stored"])
        self.assertIsNone(res["delivery"])
        msg_id = res["message_id"]
        self.assertTrue(msg_id.startswith("MSG-"))
        rc2, out2, _ = run_cli(["--root", str(root), "pending", "--role", "developer", "--thread", "T-1", "--json"])
        self.assertEqual(rc2, 0)
        items = json.loads(out2)["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["message"]["id"], msg_id)
        rc3, out3, _ = run_cli(["--root", str(root), "thread", "T-1"])
        self.assertEqual(rc3, 0)
        self.assertIn(msg_id, out3)
        self.assertIn("Investigate candidate X", out3)

    def test_reply_ack_then_completed_and_wait(self):
        root = make_root()
        _, out, _ = run_cli(["--root", str(root), "send", "--thread", "T-2", "--text", "Check timing",
                             "--no-deliver", "--json"])
        msg_id = json.loads(out)["message_id"]
        rc, _, _ = run_cli(["--root", str(root), "reply", "--message-id", msg_id, "--status", "ack",
                            "--summary", "acknowledged", "--no-notify", "--json"])
        self.assertEqual(rc, 0)
        _, p1, _ = run_cli(["--root", str(root), "pending", "--role", "developer", "--thread", "T-2", "--json"])
        self.assertEqual(len(json.loads(p1)["items"]), 1)
        rc2, o2, _ = run_cli(["--root", str(root), "reply", "--message-id", msg_id, "--status", "completed",
                              "--summary", "Timing passed", "--artifact", "timing.json", "--no-notify", "--json"])
        self.assertEqual(rc2, 0)
        self.assertEqual(json.loads(o2)["notified"], None)
        _, p2, _ = run_cli(["--root", str(root), "pending", "--role", "developer", "--thread", "T-2", "--json"])
        self.assertEqual(len(json.loads(p2)["items"]), 0)
        _, p3, _ = run_cli(["--root", str(root), "pending", "--role", "orchestrator", "--thread", "T-2", "--json"])
        self.assertEqual(len(json.loads(p3)["items"]), 1)
        rc3, o3, _ = run_cli(["--root", str(root), "wait", "--thread", "T-2", "--timeout", "1", "--json"])
        self.assertEqual(rc3, 0)
        self.assertEqual(json.loads(o3)["reply"]["summary"], "Timing passed")
        rc4, _, err4 = run_cli(["--root", str(root), "reply", "--message-id", "MSG-UNKNOWN",
                                "--status", "completed", "--summary", "x", "--no-notify"])
        self.assertEqual(rc4, 2)
        self.assertIn("unknown message", err4)

    def test_delivery_to_developer_and_reply_notification(self):
        root = make_root()
        calls = []

        def fake_api(service_path, method, path, body=None, timeout=30):
            calls.append({"method": method, "path": path, "body": body})
            return 200, {"data": {"id": f"msg_mock_{len(calls)}"}}

        with mock.patch.object(orch, "api_request", side_effect=fake_api):
            rc, out, err = run_cli(["--root", str(root), "send", "--thread", "T-3", "--text", "Run bounded probe",
                                    "--json"])
            self.assertEqual(rc, 0, err)
            res = json.loads(out)
            self.assertTrue(res["ok"] and res["delivery"]["ok"])
            self.assertEqual(res["delivery"]["api_message_id"], "msg_mock_1")
            first = calls[0]
            self.assertEqual(first["method"], "POST")
            self.assertEqual(first["path"], "/api/session/ses_dev_test/prompt")
            self.assertEqual(first["body"]["delivery"], "steer")
            self.assertTrue(first["body"]["resume"])
            self.assertIn(res["message_id"], first["body"]["text"])
            self.assertIn("orchestrate.py reply", first["body"]["text"])
            msg_id = res["message_id"]
            rc2, out2, err2 = run_cli(["--root", str(root), "reply", "--message-id", msg_id,
                                       "--status", "completed", "--summary", "Probe done",
                                       "--json"])
            self.assertEqual(rc2, 0, err2)
            rep = json.loads(out2)
            self.assertTrue(rep["notified"]["ok"])
            second = calls[-1]
            self.assertEqual(second["path"], "/api/session/ses_astra_test/synthetic")
            self.assertIn("Probe done", second["body"]["text"])

    def test_failed_delivery_is_logged_and_retry_succeeds(self):
        root = make_root()
        with mock.patch.object(orch, "api_request", return_value=(500, "server error")):
            rc, out, _ = run_cli(["--root", str(root), "send", "--thread", "T-4", "--text", "Retry me", "--json"])
            self.assertEqual(rc, 1)
            res = json.loads(out)
            self.assertFalse(res["ok"])
            msg_id = res["message_id"]
        _, p1, _ = run_cli(["--root", str(root), "pending", "--role", "developer", "--thread", "T-4", "--json"])
        self.assertEqual(len(json.loads(p1)["items"]), 1)
        with mock.patch.object(orch, "api_request", return_value=(200, {"data": {"id": "msg_retry_ok"}})):
            rc2, out2, err2 = run_cli(["--root", str(root), "deliver", "--message-id", msg_id, "--json"])
            self.assertEqual(rc2, 0, err2)
            self.assertEqual(json.loads(out2)["delivery"]["api_message_id"], "msg_retry_ok")
        events, issues = orch.read_events(root)
        self.assertEqual(issues, [])
        deliveries = [e for e in events if e.get("event") == "delivery" and e.get("message_id") == msg_id]
        self.assertEqual([d["ok"] for d in deliveries], [False, True])

    def test_incremental_events_and_wait_after_cursor(self):
        root = make_root()
        _, out, _ = run_cli(["--root", str(root), "send", "--thread", "T-5", "--text", "First",
                             "--no-deliver", "--json"])
        msg_id = json.loads(out)["message_id"]
        rc, o, _ = run_cli(["--root", str(root), "events", "--role", "developer", "--after-seq", "0", "--json"])
        self.assertEqual(rc, 0)
        d = json.loads(o)
        self.assertEqual(len(d["events"]), 1)
        self.assertGreaterEqual(d["next_seq"], 1)
        cursor = d["next_seq"]
        rc2, o2, _ = run_cli(["--root", str(root), "events", "--role", "developer", "--after-seq", str(cursor), "--json"])
        self.assertEqual(rc2, 0)
        self.assertEqual(json.loads(o2)["events"], [])
        run_cli(["--root", str(root), "reply", "--message-id", msg_id, "--status", "completed",
                 "--summary", "done", "--no-notify", "--json"])
        rc3, o3, _ = run_cli(["--root", str(root), "events", "--role", "orchestrator", "--after-seq", "0", "--json"])
        self.assertEqual(rc3, 0)
        rep = json.loads(o3)
        self.assertEqual(len(rep["events"]), 1)
        self.assertEqual(rep["events"][0]["event"], "reply")
        reply_seq = rep["events"][0]["seq"]
        rc4, o4, _ = run_cli(["--root", str(root), "wait", "--thread", "T-5", "--after-seq", str(reply_seq),
                              "--timeout", "0.2", "--poll", "0.1", "--json"])
        self.assertEqual(rc4, 1)
        self.assertIn("timeout", o4)

    def test_status_reports_roles_and_counts(self):
        root = make_root()
        _, out, _ = run_cli(["--root", str(root), "send", "--text", "Status check", "--no-deliver", "--json"])
        self.assertIn("message_id", json.loads(out))
        rc, o, _ = run_cli(["--root", str(root), "status", "--json"])
        self.assertEqual(rc, 0)
        st = json.loads(o)
        self.assertEqual(st["roles"]["orchestrator"]["name"], "Astra")
        self.assertEqual(st["events"], 1)
        self.assertEqual(len(st["pending_for_developer"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
