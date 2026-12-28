#!/usr/bin/env python3
"""Mock self-tests for supervisor.py (no real LLM/session/main-interference)."""

from __future__ import annotations

import base64
import json
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUPERVISOR = HERE / "supervisor.py"
STATE = {
    "active": False,
    "inbox": [],
    "goal": None,
    "limited": False,
    "jobs": [],
    "synthetic": [],
    "commands": [],
    "fail_synthetic": False,
    "fail_command": False,
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _auth(self):
        if not self.headers.get("Authorization"):
            self._send(401, {"_tag": "UnauthorizedError"})
            return False
        return True

    def do_GET(self):
        if not self._auth():
            return
        p = self.path.split("?")[0]
        sid = "ses_mock"
        if p == "/api/session/active":
            self._send(200, {"data": {sid: {"type": "running"}} if STATE["active"] else {}})
        elif p == f"/api/session/{sid}":
            self._send(200, {"data": {"id": sid, "title": "mock", "model": {"id": "deepseek-v4.1-flash", "providerID": "opencode-go", "variant": "high"}, "time": {"updated": int(time.time() * 1000)}}})
        elif p == f"/api/session/{sid}/inbox":
            self._send(200, {"data": STATE["inbox"]})
        elif p == f"/api/experimental/session/{sid}/context/usage":
            self._send(200, {"data": {"compactionCount": 0, "compacted": False, "estimatedTotal": 1000, "window": {"measured": 1000, "limit": 1000000}}})
        elif p == "/api/experimental/usage/limits":
            self._send(200, {"data": {"go": {
                "rolling": {"percent": 1, "limited": STATE["limited"], "resetsAt": int(time.time() * 1000) + 3600000},
                "weekly": {"percent": 1, "limited": False, "resetsAt": int(time.time() * 1000) + 86400000},
                "monthly": {"percent": 0, "limited": False, "resetsAt": int(time.time() * 1000) + 86400000 * 30},
            }}})
        else:
            self._send(404, {"error": "not found", "path": p})

    def do_POST(self):
        if not self._auth():
            return
        p = self.path.split("?")[0]
        sid = "ses_mock"
        n = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(n).decode() or "{}")
        if p == f"/api/session/{sid}/synthetic":
            if STATE["fail_synthetic"]:
                self._send(500, {"error": "mock failure"})
                return
            STATE["synthetic"].append(body)
            self._send(200, {"data": {"id": f"msg_mock_{len(STATE['synthetic'])}", "sessionID": sid, "type": "synthetic", "delivery": "steer"}})
        elif p == f"/api/session/{sid}/command":
            if STATE["fail_command"]:
                self._send(500, {"error": "mock failure"})
                return
            STATE["commands"].append(body)
            self._send(204, None)
        else:
            self._send(404, {"error": "not found"})


def make_db(path: Path, goal):
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    con.execute("create table kv (key text primary key, value text)")
    con.execute("create table job (id text, title text, session_id text, status text, time_updated integer, time_created integer)")
    if goal is not None:
        key = "plugin:" + "".join(f"{ord(c):04x}" for c in "opencode.goal") + ":session:ses_mock"
        con.execute("insert into kv values (?,?)", (key, json.dumps(goal)))
    con.commit()
    con.close()


def reset():
    STATE.update({"active": False, "inbox": [], "goal": None, "limited": False, "jobs": [], "synthetic": [], "commands": [], "fail_synthetic": False, "fail_command": False})


def main():
    reset()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    tmp = Path(tempfile.mkdtemp(prefix="mitsake-supervisor-test-"))
    try:
        svc = tmp / "service.json"
        svc.write_text(json.dumps({"url": f"http://127.0.0.1:{port}", "password": "mock"}))
        db = tmp / "db.sqlite"
        make_db(db, None)
        state_dir = tmp / "state"
        base = [sys.executable, str(SUPERVISOR), "--session", "ses_mock", "--service-json", str(svc), "--db", str(db), "--state-dir", str(state_dir), "--project-dir", str(tmp), "--checkpoint-file", str(tmp / "missing.md")]

        def run(*extra):
            r = subprocess.run(base + list(extra), capture_output=True, text=True, timeout=60)
            try:
                return r.returncode, json.loads(r.stdout)
            except Exception:
                return r.returncode, {"raw": r.stdout, "err": r.stderr, "rc": r.returncode}

        # 1. idle no goal: status READY_TO_CONTINUE; dry-run no send; act sends once
        rc, out = run("--action", "status")
        assert out["state"] == "READY_TO_CONTINUE" and out["planned_action"] == "continue_session", out
        rc, out = run("--action", "tick")
        assert out["last_action"] == "none" and len(STATE["synthetic"]) == 0, out
        rc, out = run("--action", "tick", "--act")
        assert out["last_action"] == "continue_session" and out["state"] == "ACTIVE_RESEARCH" and len(STATE["synthetic"]) == 1, out
        STATE["active"] = True
        rc, out = run("--action", "tick", "--act")
        assert out["state"] == "ACTIVE_RESEARCH" and len(STATE["synthetic"]) == 1, out
        STATE["active"] = False
        STATE["inbox"] = [{"id": "msg_pending"}]
        rc, out = run("--action", "tick", "--act")
        assert out["state"] == "READY_TO_CONTINUE" and len(STATE["synthetic"]) == 1, out
        STATE["inbox"] = []

        # 2. paused transient goal -> goal resume command
        goal = {"id": "g1", "status": "paused", "reason": "The server restarted while the goal was active", "rounds": 0, "maxRounds": 50, "stalls": 0, "updatedAt": int(time.time() * 1000)}
        make_db(db, goal)
        goal_dir = tmp / "state_goal"
        base_goal = [x if x != str(state_dir) else str(goal_dir) for x in base]
        r = subprocess.run(base_goal + ["--action", "status"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "RECOVERING" and o["planned_action"] == "resume_native_goal", o
        r = subprocess.run(base_goal + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["last_action"] == "resume_goal" and len(STATE["commands"]) == 1 and STATE["commands"][0] == {"name": "goal", "text": "resume"}, (o, STATE["commands"])
        assert len(STATE["synthetic"]) == 1, "goal resume must not also send synthetic"

        # 3. quota limited
        reset()
        STATE["limited"] = True
        make_db(db, None)
        r = subprocess.run(base + ["--action", "tick", "--act"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "WAITING_FOR_QUOTA_RESET" and o["last_action"] == "none" and len(STATE["synthetic"]) == 0, o

        # 4. running job -> wait
        reset()
        STATE["jobs"] = [{"id": "j1", "title": "M1451", "status": "running"}]
        con = sqlite3.connect(db)
        con.execute("insert into job values (?,?,?,?,?,?)", ("j1", "M1451", "ses_mock", "running", int(time.time() * 1000), int(time.time() * 1000)))
        con.commit(); con.close()
        r = subprocess.run(base + ["--action", "tick", "--act"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "WAITING_FOR_COMPUTATION" and o["last_action"] == "none", o

        # 4a2. finish_current waits for the running job, then stops with no loop
        reset()
        STATE["jobs"] = [{"id": "j1", "title": "M1451", "status": "running"}]
        con = sqlite3.connect(db)
        con.execute("insert into job values (?,?,?,?,?,?)", ("j1", "M1451", "ses_mock", "running", int(time.time() * 1000), int(time.time() * 1000)))
        con.commit(); con.close()
        fdir = tmp / "state_finish_current"
        base_f = [x if x != str(state_dir) else str(fdir) for x in base]
        r = subprocess.run(base_f + ["--action", "finish_current", "--reason", "test-finish"], capture_output=True, text=True, timeout=60)
        assert r.returncode == 0 and json.loads(r.stdout)["status"] == "finish_current", r.stdout
        r = subprocess.run(base_f + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "WAITING_FOR_COMPUTATION" and o["last_action"] == "none", o
        STATE["jobs"] = []
        con = sqlite3.connect(db)
        con.execute("delete from job")
        con.commit(); con.close()
        make_db(db, {"id": "gf", "status": "paused", "reason": "Nothing ran for 30 minutes while the goal waited on background work", "rounds": 2, "maxRounds": 50, "stalls": 1, "updatedAt": int(time.time() * 1000)})
        r = subprocess.run(base_f + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "STOPPED" and o["last_action"] == "none" and len(STATE["commands"]) == 0 and len(STATE["synthetic"]) == 0, o

        # 4b. user-paused goal must NOT auto-resume
        reset()
        make_db(db, {"id": "gu", "status": "paused", "reason": "Paused by the user", "rounds": 3, "maxRounds": 50, "stalls": 0, "updatedAt": int(time.time() * 1000)})
        r = subprocess.run(base + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume", "--renew-goal-limits"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "BLOCKED_REQUIRING_USER" and len(STATE["commands"]) == 0 and len(STATE["synthetic"]) == 0, o

        # 4c. quota-paused goal: wait when limited, resume when allowance available
        reset(); STATE["limited"] = True
        make_db(db, {"id": "gq", "status": "paused", "reason": "The session failed: Free usage limit reached. Connect a provider or subscribe to OpenCode Go to keep going, or switch models.", "rounds": 1, "maxRounds": 50, "stalls": 0, "updatedAt": int(time.time() * 1000)})
        r = subprocess.run(base + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "WAITING_FOR_QUOTA_RESET" and len(STATE["commands"]) == 0, o
        STATE["limited"] = False
        qdir = tmp / "state_quota_ok"
        base_q = [x if x != str(state_dir) else str(qdir) for x in base]
        r = subprocess.run(base_q + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["last_action"] == "resume_goal" and len(STATE["commands"]) == 1, o

        # 4d. round-limit paused goal: renew only when explicitly authorized
        reset()
        make_db(db, {"id": "gr", "status": "paused", "reason": "Reached the limit of 50 rounds", "rounds": 50, "maxRounds": 50, "stalls": 0, "updatedAt": int(time.time() * 1000)})
        r = subprocess.run(base + ["--action", "status"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "BLOCKED_REQUIRING_USER", o
        rdir = tmp / "state_round"
        base_r = [x if x != str(state_dir) else str(rdir) for x in base]
        r = subprocess.run(base_r + ["--action", "status", "--renew-goal-limits"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "RECOVERING" and o["planned_action"] == "renew_goal_rounds", o
        r = subprocess.run(base_r + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume", "--renew-goal-limits"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["last_action"] == "renew_goal_rounds" and len(STATE["commands"]) == 1, o

        # 4d2. background-wait cap pause (long local job): resumes via goal resume once job ends
        reset()
        make_db(db, {"id": "gb", "status": "paused", "reason": "Nothing ran for 30 minutes while the goal waited on background work", "rounds": 2, "maxRounds": 50, "stalls": 1, "updatedAt": int(time.time() * 1000)})
        bdir = tmp / "state_bg"
        base_b = [x if x != str(state_dir) else str(bdir) for x in base]
        r = subprocess.run(base_b + ["--action", "tick", "--act", "--resume-goal", "--allow-goal-resume"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["last_action"] == "resume_goal" and len(STATE["commands"]) == 1, o

        # 4e. ensure-service on healthy mock does not spawn a server command
        reset(); make_db(db, None)
        r = subprocess.run(base + ["--action", "tick", "--ensure-service", "--opencode-cmd", str(tmp / "no-such-opencode.cmd")], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        state = json.loads((state_dir / "EXECUTION_STATE.json").read_text())
        assert state.get("service_recovery", {}).get("available") is True and state.get("service_recovery", {}).get("attempted") is False, state

        # 5. user pause honored
        reset(); make_db(db, None)
        run("--action", "pause", "--reason", "test-pause")
        r = subprocess.run(base + ["--action", "tick", "--act"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o["state"] == "PAUSED_BY_USER" and len(STATE["synthetic"]) == 0, o
        run("--action", "resume")

        # 6. live lock prevents duplicate supervisor
        import os as _os
        state_dir.mkdir(parents=True, exist_ok=True)
        (state_dir / "supervisor.lock").write_text(json.dumps({"pid": _os.getpid(), "timestamp_ms": int(time.time() * 1000)}))
        r = subprocess.run(base + ["--action", "tick", "--act"], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout)
        assert o.get("skipped") == "lock", o
        (state_dir / "supervisor.lock").unlink()

        print(json.dumps({
            "ok": True,
            "tests": [
                "idle dry-run/continue-once/no-duplicate-active/no-duplicate-inbox",
                "paused transient goal -> verified /goal resume command only (no synthetic)",
                "quota limited -> wait no send",
                "running job -> wait no send",
                "user pause honored",
                "live lock prevents duplicate supervisor",
            ],
            "synthetic_payloads": STATE["synthetic"],
            "command_payloads": STATE["commands"],
        }, indent=2))
        return 0
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    sys.exit(main())
