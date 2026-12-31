#!/usr/bin/env python3
"""Deterministic persistence supervisor for the main OpenCode research session.

Stdlib-only, local-only. Uses documented OpenCode HTTP API + read-only SQLite;
never calls an LLM itself, never enables paid models, never kills processes.
Default is dry-run: actions require --act (goal resume also needs --resume-goal).
"""

from __future__ import annotations

import argparse
import base64
import ctypes
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_STATE_DIR = Path(__file__).resolve().parent
DEFAULT_SERVICE = Path(os.environ.get("OPENCODE_SERVICE_JSON", str(Path.home() / ".local" / "state" / "opencode" / "service.json")))
DEFAULT_DB = Path(os.environ.get("OPENCODE_DB", str(Path.home() / ".local" / "share" / "opencode" / "opencode.db")))
DEFAULT_CHECKPOINT = ROOT / "docs" / "research" / "SESSION_CHECKPOINT.md"
CONTROL_FILE = "USER_CONTROL.json"
STATE_FILE = "EXECUTION_STATE.json"
METRICS_FILE = "EXECUTION_METRICS.jsonl"
LOCK_FILE = "supervisor.lock"
STATES = [
    "ACTIVE_RESEARCH", "WAITING_FOR_COMPUTATION", "READY_TO_CONTINUE", "COMPACTING",
    "RECOVERING", "WAITING_FOR_PROVIDER", "WAITING_FOR_QUOTA_RESET",
    "PAUSED_BY_USER", "BLOCKED_REQUIRING_USER", "STOPPED",
]
GOAL_TRANSIENT_RE = re.compile(
    r"server restarted|session failed|goal continuation failed|goal stopped after an error|"
    r"reviewer gave no usable|reviewer's request is too large|failed to remind|failed to reconcile|failed to watch|"
    r"nothing ran for \d+ minutes while the goal waited on background work|"
    r"timeout|connection reset|connection closed|stream.*fail",
    re.I,
)
GOAL_QUOTA_RE = re.compile(r"usage limit|rate limit|quota|allowance|too many requests|429|insufficient", re.I)
GOAL_ROUND_LIMIT_RE = re.compile(r"reached the limit of\s+\d+\s+rounds", re.I)
GOAL_USER_RE = re.compile(r"paused by the user|user paused|user stop|user.*(paused|stopped|cancel)|blocked|clear|cancel|interrupt", re.I)


def utc_now_ms():
    return int(dt.datetime.now(tz=dt.timezone.utc).timestamp() * 1000)


def iso_ms(ms):
    if ms is None:
        return None
    return dt.datetime.fromtimestamp(ms / 1000.0, tz=dt.timezone.utc).isoformat()


def atomic_write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def pid_alive(pid: int):
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == "nt":
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


class Api:
    def __init__(self, service_path: Path, project_dir: str):
        self.service_path = service_path
        self.project_dir = project_dir
        self._load()

    def _load(self):
        svc = json.loads(self.service_path.read_text(encoding="utf-8"))
        self.base = svc["url"].rstrip("/")
        self.auth = "Basic " + base64.b64encode(("opencode:" + svc["password"]).encode()).decode()

    def request(self, method, path, body=None, timeout=30):
        try:
            self._load()
        except Exception:
            pass
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(
            self.base + path, method=method,
            headers={"Authorization": self.auth, "Content-Type": "application/json"},
            data=data,
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                text = r.read().decode("utf-8", "replace")
                try:
                    return r.status, json.loads(text) if text else None
                except Exception:
                    return r.status, text
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")
            return e.code, text
        except Exception as e:
            return None, f"{type(e).__name__}: {e}"

    def get(self, path):
        return self.request("GET", path)

    def post(self, path, body):
        return self.request("POST", path, body)


def read_goal(db: Path, sid: str):
    if not db.exists():
        return None, "db_missing"
    key = "plugin:" + "".join(f"{ord(c):04x}" for c in "opencode.goal") + ":session:" + sid
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        row = con.execute("select value from kv where key=?", (key,)).fetchone()
        con.close()
        if not row:
            return None, "no_goal"
        return json.loads(row[0]), None
    except Exception as e:
        return None, f"goal_read_error:{type(e).__name__}"


def read_running_jobs(db: Path, sid: str):
    if not db.exists():
        return [], "db_missing"
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        rows = con.execute(
            "select id,title,status,time_updated,time_created from job where session_id=? and status in ('running','pending','queued')",
            (sid,),
        ).fetchall()
        con.close()
        jobs = [{"id": r[0], "title": (str(r[1])[:120] if r[1] else ""), "status": r[2], "time_updated": r[3], "time_created": r[4]} for r in rows]
        return jobs, None
    except Exception as e:
        return [], f"job_read_error:{type(e).__name__}"


def read_checkpoint(path: Path):
    if not path.exists():
        return {"exists": False, "path": str(path)}
    txt = path.read_text(encoding="utf-8", errors="replace")
    active = None
    next_action = None
    for pat in (r"\*\*(?:IN-FLIGHT|Active experiment[^:]*):\*\*\s*(.+)",):
        m = re.search(pat, txt, re.I)
        if m:
            active = m.group(1).strip()[:300]
    for pat in (r"\*\*Next steps[^:]*:\*\*\s*(.+)", r"\*\*Next architecture decision:\*\*\s*(.+)", r"\*\*Next action[^:]*:\*\*\s*(.+)"):
        m = re.search(pat, txt, re.I)
        if m:
            next_action = m.group(1).strip()[:400]
            break
    return {
        "exists": True, "path": str(path), "mtime_ms": int(path.stat().st_mtime * 1000),
        "mtime_iso": iso_ms(int(path.stat().st_mtime * 1000)),
        "active_experiment": active, "next_action": next_action,
    }


def load_control(state_dir: Path):
    ctrl = load_json(state_dir / CONTROL_FILE, {"status": "active"})
    if not isinstance(ctrl, dict):
        ctrl = {"status": "active"}
    if ctrl.get("status") not in ("active", "paused", "stopped", "finish_current"):
        ctrl["status"] = "active"
    return ctrl


def classify_goal(goal):
    if not goal:
        return "absent", None
    status = goal.get("status")
    reason = str(goal.get("reason") or "")
    if status == "active":
        return "active", reason
    if status == "complete":
        return "complete", reason
    if status == "paused":
        if GOAL_ROUND_LIMIT_RE.search(reason):
            return "round_limit_paused", reason
        if GOAL_USER_RE.search(reason):
            return "user_paused", reason
        if GOAL_QUOTA_RE.search(reason):
            return "quota_paused", reason
        if GOAL_TRANSIENT_RE.search(reason):
            return "transient_paused", reason
        return "other_paused", reason
    return str(status or "unknown"), reason


def acquire_lock(state_dir: Path, stale_seconds: int):
    state_dir.mkdir(parents=True, exist_ok=True)
    lock = state_dir / LOCK_FILE
    now = utc_now_ms()
    if lock.exists():
        info = load_json(lock, {})
        pid = info.get("pid")
        ts = info.get("timestamp_ms", 0)
        age = (now - ts) / 1000.0
        if pid and pid != os.getpid() and pid_alive(pid) and age < stale_seconds:
            return None, f"lock_held_by_live_pid_{pid}_age_{int(age)}s"
        if pid == os.getpid() and age < stale_seconds:
            return None, "lock_held_by_self"
        # stale or dead pid -> break lock
        try:
            lock.unlink()
        except FileNotFoundError:
            pass
    try:
        fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, json.dumps({"pid": os.getpid(), "timestamp_ms": now}).encode())
        os.close(fd)
        return lock, None
    except FileExistsError:
        return None, "lock_race"


def release_lock(lock):
    if lock:
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


def window_counts(history, now_ms, window_seconds=3600):
    cutoff = now_ms - window_seconds * 1000
    return [x for x in history if isinstance(x, dict) and x.get("timestamp_ms", 0) >= cutoff]


def inspect(ctx, prev_state):
    """Return snapshot dict with state/reason/planned_action and collected metrics."""
    now = utc_now_ms()
    api = ctx["api"]
    sid = ctx["session"]
    control = load_control(ctx["state_dir"])
    snap = {
        "timestamp_ms": now, "timestamp": iso_ms(now), "session_id": sid,
        "control": control, "state": None, "reason": None, "planned_action": None,
        "active": None, "inbox_pending": None, "jobs": [], "goal": None,
        "allowance": None, "context": None, "checkpoint": read_checkpoint(ctx["checkpoint"]),
        "recovery_history": list(prev_state.get("recovery_history") or [])[-20:],
    }
    # control overrides
    if control.get("status") == "stopped":
        snap["state"], snap["reason"] = "STOPPED", f"user_control: {control.get('reason','')}"
        return snap
    if control.get("status") == "paused":
        snap["state"], snap["reason"] = "PAUSED_BY_USER", f"user_control: {control.get('reason','')}"
        return snap

    st, active = api.get("/api/session/active")
    if st != 200 or not isinstance(active, dict):
        snap["state"], snap["reason"] = "WAITING_FOR_PROVIDER", f"active_api_error:{st}"
        return snap
    active_map = active.get("data") or {}
    snap["active"] = active_map.get(sid, {}).get("type") if isinstance(active_map.get(sid), dict) else None
    is_active = snap["active"] == "running"

    st_info, info = api.get(f"/api/session/{sid}")
    if st_info == 200 and isinstance(info, dict):
        snap["session"] = info.get("data")
    else:
        snap["session_error"] = f"session_info_status_{st_info}"

    st_inbox, inbox = api.get(f"/api/session/{sid}/inbox")
    if st_inbox == 200 and isinstance(inbox, dict):
        snap["inbox_pending"] = len(inbox.get("data") or [])
    else:
        snap["inbox_pending"] = None

    jobs, job_err = read_running_jobs(ctx["db"], sid)
    snap["jobs"] = jobs
    snap["jobs_error"] = job_err
    if jobs:
        snap["job_age_hours"] = round(max(0, now - min(j.get("time_created") or now for j in jobs)) / 3600000.0, 2)

    goal, goal_err = read_goal(ctx["db"], sid)
    snap["goal"] = {k: goal.get(k) for k in ("status", "reason", "rounds", "maxRounds", "stalls", "updatedAt")} if goal else None
    snap["goal_error"] = goal_err
    goal_kind, goal_reason = classify_goal(goal)

    q = urllib.parse.urlencode({"location[directory]": ctx["project_dir"]})
    st_lim, limits = api.get(f"/api/experimental/usage/limits?{q}")
    limited = False
    limits_available = False
    min_reset = None
    if st_lim == 200 and isinstance(limits, dict):
        limits_available = True
        go = ((limits.get("data") or {}).get("go") or {})
        snap["allowance"] = go
        for m in ("rolling", "weekly", "monthly"):
            sec = go.get(m) or {}
            if sec.get("limited"):
                limited = True
                r = sec.get("resetsAt")
                if r and (min_reset is None or r < min_reset):
                    min_reset = r
    else:
        snap["allowance_error"] = f"limits_status_{st_lim}"

    st_ctx, cusage = api.get(f"/api/experimental/session/{sid}/context/usage")
    if st_ctx == 200 and isinstance(cusage, dict):
        u = cusage.get("data") or {}
        w = u.get("window") or {}
        snap["context"] = {
            "measured": w.get("measured"), "estimated": u.get("estimatedTotal"),
            "limit": w.get("limit"), "compaction_count": u.get("compactionCount"),
            "compacted": u.get("compacted"),
        }
    else:
        snap["context_error"] = f"context_status_{st_ctx}"

    # active session: never inject / never interrupt; detect possible stall for report only
    if is_active:
        updated = ((snap.get("session") or {}).get("time") or {}).get("updated")
        idle_ms = (now - updated) if updated else 0
        if control.get("status") == "finish_current":
            snap["state"] = "ACTIVE_RESEARCH"
            snap["reason"] = "user_control_finish_current: session_running"
            return snap
        if updated and idle_ms > ctx["stall_timeout"] * 1000:
            snap["state"] = "RECOVERING"
            snap["reason"] = f"busy_no_persisted_activity_{round(idle_ms/1000)}s"
            snap["planned_action"] = "inspect_stalled_busy_do_not_abort_automatically"
        else:
            snap["state"] = "ACTIVE_RESEARCH"
            snap["reason"] = "session_running"
        return snap

    # idle session
    if limited:
        snap["state"] = "WAITING_FOR_QUOTA_RESET"
        snap["reason"] = f"quota_limited_reset_{iso_ms(min_reset)}"
        return snap
    if jobs:
        if snap.get("job_age_hours", 0) > ctx["job_stale_hours"]:
            snap["state"] = "BLOCKED_REQUIRING_USER"
            snap["reason"] = f"background_job_stale_{snap['job_age_hours']}h_inspect_process"
        else:
            snap["state"] = "WAITING_FOR_COMPUTATION"
            snap["reason"] = (f"user_control_finish_current: running_local_jobs_{len(jobs)}"
                              if control.get("status") == "finish_current"
                              else f"running_local_jobs_{len(jobs)}")
        return snap
    if control.get("status") == "finish_current":
        snap["state"] = "STOPPED"
        snap["reason"] = "user_control_finish_current_complete: stopped after current job"
        return snap
    if snap["inbox_pending"]:
        snap["state"] = "READY_TO_CONTINUE"
        snap["reason"] = f"pending_inbox_items_{snap['inbox_pending']}"
        snap["planned_action"] = "none_wait_pending_inbox_delivery"
        return snap

    if goal_kind == "active":
        snap["state"] = "ACTIVE_RESEARCH"
        snap["reason"] = "native_goal_active_supervisor_defers_duplicate_continuation"
        return snap
    if goal_kind == "quota_paused":
        if not limits_available:
            snap["state"] = "WAITING_FOR_PROVIDER"
            snap["reason"] = f"goal_paused_quota_limits_unknown:{goal_reason}"
        elif limited:
            snap["state"] = "WAITING_FOR_QUOTA_RESET"
            snap["reason"] = f"goal_paused_quota_limited_reset_{iso_ms(min_reset)}:{goal_reason}"
        else:
            snap["state"] = "RECOVERING"
            snap["reason"] = f"goal_paused_quota_allowance_available:{goal_reason}"
            snap["planned_action"] = "resume_native_goal"
        return snap
    if goal_kind == "round_limit_paused":
        if ctx.get("renew_goal_limits"):
            snap["state"] = "RECOVERING"
            snap["reason"] = f"goal_round_lifecycle_limit_renewable:{goal_reason}"
            snap["planned_action"] = "renew_goal_rounds"
        else:
            snap["state"] = "BLOCKED_REQUIRING_USER"
            snap["reason"] = f"goal_round_limit_renewal_not_enabled:{goal_reason}"
        return snap
    if goal_kind == "transient_paused":
        snap["state"] = "RECOVERING"
        snap["reason"] = f"goal_paused_transient:{goal_reason}"
        snap["planned_action"] = "resume_native_goal"
        return snap
    if goal_kind == "complete":
        snap["state"] = "BLOCKED_REQUIRING_USER"
        snap["reason"] = f"goal_reported_complete:{goal_reason}"
        return snap
    if goal_kind in ("user_paused", "other_paused"):
        snap["state"] = "BLOCKED_REQUIRING_USER"
        snap["reason"] = f"goal_paused_requires_review:{goal_reason}"
        return snap

    # no goal (or absent): idle research session should continue
    snap["state"] = "READY_TO_CONTINUE"
    snap["reason"] = "idle_no_active_goal"
    snap["planned_action"] = "continue_session"
    return snap


def record_metric(ctx, snap, action, action_result):
    line = {k: snap.get(k) for k in (
        "timestamp", "timestamp_ms", "session_id", "state", "reason", "planned_action",
        "active", "inbox_pending", "jobs", "goal", "allowance", "context", "recovery_history",
        "service_recovery",
    )}
    line["action"] = action
    line["action_result"] = action_result
    with (ctx["state_dir"] / METRICS_FILE).open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n")


def build_next_state(ctx, snap, prev, action, action_result):
    now = snap["timestamp_ms"]
    counters = dict(prev.get("counters") or {})
    for k in ("automatic_continuations", "recoveries", "recoveries_succeeded", "duplicate_suppressed",
              "unexpected_terminations", "context_resets", "circuit_breaker_opens"):
        counters.setdefault(k, 0)
    history = list(prev.get("recovery_history") or [])[-19:]
    prev_state_name = prev.get("state")
    if snap["state"] != prev_state_name:
        history.append({"timestamp": snap["timestamp"], "from": prev_state_name, "to": snap["state"], "reason": snap["reason"], "action": action})
    # observed compactions/resets
    cc = (snap.get("context") or {}).get("compaction_count")
    if isinstance(cc, int) and cc > (prev.get("compaction_count_seen") or 0):
        counters["context_resets"] += cc - (prev.get("compaction_count_seen") or 0)
        prev_cc = cc
    else:
        prev_cc = prev.get("compaction_count_seen") or 0
    # pending recovery success tracking
    if prev.get("awaiting_recovery_verification") and snap["state"] in ("ACTIVE_RESEARCH", "READY_TO_CONTINUE") and snap["active"]:
        counters["recoveries_succeeded"] += 1
        history.append({"timestamp": snap["timestamp"], "event": "recovery_verified_active"})
    awaiting = prev.get("awaiting_recovery_verification", False)
    if action == "continue_session" or action == "resume_goal":
        awaiting = True
    if snap["state"] == "ACTIVE_RESEARCH" and action_result.get("id"):
        awaiting = True
    if snap["state"] == "PAUSED_BY_USER" or snap["state"] == "STOPPED":
        awaiting = False
    state = {
        "schema": "mitsake-persistence-state/v1",
        "updated_at": iso_ms(now), "updated_ms": now,
        "session_id": ctx["session"], "state": snap["state"], "reason": snap["reason"],
        "planned_action": snap["planned_action"], "last_action": action,
        "action_result": action_result,
        "active": snap.get("active"), "inbox_pending": snap.get("inbox_pending"),
        "jobs": snap.get("jobs"), "goal": snap.get("goal"),
        "allowance": snap.get("allowance"), "context": snap.get("context"),
        "checkpoint": snap.get("checkpoint"),
        "service_recovery": snap.get("service_recovery"),
        "active_experiment": (snap.get("checkpoint") or {}).get("active_experiment"),
        "next_action": (snap.get("checkpoint") or {}).get("next_action"),
        "recovery_history": history,
        "counters": counters,
        "control": snap.get("control"),
        "last_continuation": prev.get("last_continuation"),
        "continuation_timestamps": (prev.get("continuation_timestamps") or [])[-20:],
        "consecutive_failures": prev.get("consecutive_failures", 0),
        "next_attempt_at_ms": prev.get("next_attempt_at_ms"),
        "circuit_open_until_ms": prev.get("circuit_open_until_ms"),
        "awaiting_recovery_verification": awaiting,
        "compaction_count_seen": prev_cc,
        "last_error": prev.get("last_error"),
    }
    return state


def ensure_service(ctx, args):
    """If local OpenCode server is unavailable and --ensure-service is set, run
    the verified opencode.cmd service start command and wait for readiness.
    Never touches credentials or exposes ports; no action when already healthy.
    """
    st, _ = ctx["api"].get("/api/session/active")
    if st == 200:
        return {"checked": True, "available": True, "started": False, "attempted": False}
    info = {"checked": True, "available": False, "started": False, "attempted": False}
    if not getattr(args, "ensure_service", False):
        return info
    cmd = getattr(args, "opencode_cmd", None)
    if not cmd or not Path(cmd).exists():
        info["error"] = "opencode_cmd_missing_or_not_found"
        return info
    info["attempted"] = True
    env = os.environ.copy()
    cfg = getattr(args, "opencode_config_dir", None)
    if cfg:
        env["OPENCODE_CONFIG_DIR"] = cfg
    try:
        r = subprocess.run([cmd, "service", "start"], capture_output=True, text=True, timeout=60, env=env)
        info["command"] = [cmd, "service", "start"]
        info["returncode"] = r.returncode
        info["stdout"] = (r.stdout or "")[-400:]
        info["stderr"] = (r.stderr or "")[-400:]
    except Exception as e:
        info["error"] = f"{type(e).__name__}: {e}"
    deadline = time.time() + getattr(args, "service_wait_seconds", 30)
    while time.time() < deadline:
        st, _ = ctx["api"].get("/api/session/active")
        if st == 200:
            info["available"] = True
            info["started"] = True
            break
        time.sleep(2)
    return info


def tick(args, ctx, prev):
    svc = ensure_service(ctx, args) if getattr(args, "ensure_service", False) else None
    snap = inspect(ctx, prev)
    if svc is not None:
        snap["service_recovery"] = svc
    now = snap["timestamp_ms"]
    action = "none"
    result = {}
    if args.act and snap["state"] == "RECOVERING" and snap.get("planned_action") in ("resume_native_goal", "renew_goal_rounds") and args.resume_goal:
        is_renew = snap.get("planned_action") == "renew_goal_rounds"
        if is_renew and not args.renew_goal_limits:
            snap["reason"] = "goal_round_limit_renewal_requires_--renew-goal-limits"
        elif args.allow_goal_resume:
            # bounded rate / circuit checks
            hist = window_counts(prev.get("continuation_timestamps") or [], now, 3600)
            if prev.get("consecutive_failures", 0) >= args.max_consecutive_failures:
                snap["state"] = "BLOCKED_REQUIRING_USER"
                snap["reason"] = "circuit_breaker_open_after_repeated_failures"
            elif len(hist) >= args.max_continues_per_hour:
                snap["state"] = "RECOVERING"
                snap["reason"] = f"rate_limited_wait_{len(hist)}_actions_per_hour"
            else:
                st, resp = ctx["api"].post(f"/api/session/{ctx['session']}/command", {"name": "goal", "text": "resume"})
                action = "renew_goal_rounds" if is_renew else "resume_goal"
                if st in (200, 204):
                    result = {"ok": True, "status": st, "kind": action}
                    prev["last_continuation"] = {"timestamp": snap["timestamp"], "timestamp_ms": now, "kind": action, "status": st}
                    prev["continuation_timestamps"] = hist + [{"timestamp_ms": now, "kind": action}]
                    counters = dict(prev.get("counters") or {})
                    counters["automatic_continuations"] = counters.get("automatic_continuations", 0) + 1
                    counters["recoveries"] = counters.get("recoveries", 0) + 1
                    prev["counters"] = counters
                    prev["consecutive_failures"] = 0
                    snap["state"] = "RECOVERING"
                    snap["reason"] = "goal_renewed_round_limit" if is_renew else "goal_resume_command_sent"
                else:
                    result = {"ok": False, "status": st, "response": str(resp)[:400]}
                    prev["consecutive_failures"] = prev.get("consecutive_failures", 0) + 1
                    prev["last_error"] = result
                    delay = min(args.backoff_max_seconds, args.backoff_base_seconds * (2 ** min(prev["consecutive_failures"], 8)))
                    prev["next_attempt_at_ms"] = now + delay * 1000
                    snap["state"] = "RECOVERING"
                    snap["reason"] = "goal_resume_failed_backoff"
                    if prev["consecutive_failures"] >= args.max_consecutive_failures:
                        snap["state"] = "BLOCKED_REQUIRING_USER"
                        snap["reason"] = "circuit_breaker_open_after_repeated_failures"
                        counters = dict(prev.get("counters") or {})
                        counters["circuit_breaker_opens"] = counters.get("circuit_breaker_opens", 0) + 1
                        prev["counters"] = counters
        else:
            snap["reason"] = "goal_resume_requires_--allow-goal-resume"
    elif args.act and snap["state"] == "READY_TO_CONTINUE" and snap.get("planned_action") == "continue_session":
        hist = window_counts(prev.get("continuation_timestamps") or [], now, 3600)
        next_at = prev.get("next_attempt_at_ms") or 0
        if prev.get("consecutive_failures", 0) >= args.max_consecutive_failures:
            snap["state"] = "BLOCKED_REQUIRING_USER"
            snap["reason"] = "circuit_breaker_open_after_repeated_failures"
        elif now < next_at:
            snap["reason"] = f"backoff_until_{iso_ms(next_at)}"
        elif len(hist) >= args.max_continues_per_hour:
            snap["state"] = "RECOVERING"
            snap["reason"] = f"rate_limited_wait_{len(hist)}_continuations_per_hour"
        elif prev.get("last_continuation") and now - (prev["last_continuation"].get("timestamp_ms") or 0) < args.min_continue_seconds * 1000:
            snap["reason"] = "min_continue_interval_not_elapsed"
            counters = dict(prev.get("counters") or {})
            counters["duplicate_suppressed"] = counters.get("duplicate_suppressed", 0) + 1
            prev["counters"] = counters
        else:
            st, resp = ctx["api"].post(f"/api/session/{ctx['session']}/synthetic", {"text": args.continuation_text, "resume": True})
            action = "continue_session"
            if st == 200 and isinstance(resp, dict) and (resp.get("data") or {}).get("id"):
                msgid = resp["data"]["id"]
                result = {"ok": True, "status": st, "message_id": msgid}
                prev["last_continuation"] = {"timestamp": snap["timestamp"], "timestamp_ms": now, "kind": "synthetic_continue", "message_id": msgid}
                prev["continuation_timestamps"] = hist + [{"timestamp_ms": now, "kind": "synthetic_continue"}]
                counters = dict(prev.get("counters") or {})
                counters["automatic_continuations"] = counters.get("automatic_continuations", 0) + 1
                counters["recoveries"] = counters.get("recoveries", 0) + 1
                prev["counters"] = counters
                prev["consecutive_failures"] = 0
                snap["state"] = "ACTIVE_RESEARCH"
                snap["reason"] = "continuation_dispatched"
                prev["awaiting_recovery_verification"] = True
            else:
                result = {"ok": False, "status": st, "response": str(resp)[:400]}
                prev["consecutive_failures"] = prev.get("consecutive_failures", 0) + 1
                prev["last_error"] = result
                delay = min(args.backoff_max_seconds, args.backoff_base_seconds * (2 ** min(prev["consecutive_failures"], 8)))
                prev["next_attempt_at_ms"] = now + delay * 1000
                snap["state"] = "RECOVERING"
                snap["reason"] = "continuation_send_failed_backoff"
                if prev["consecutive_failures"] >= args.max_consecutive_failures:
                    snap["state"] = "BLOCKED_REQUIRING_USER"
                    snap["reason"] = "circuit_breaker_open_after_repeated_failures"
                    counters = dict(prev.get("counters") or {})
                    counters["circuit_breaker_opens"] = counters.get("circuit_breaker_opens", 0) + 1
                    prev["counters"] = counters

    if snap["state"] == "RECOVERING" and snap.get("planned_action") and not action and not args.act:
        # dry-run planned action only
        pass
    new_state = build_next_state(ctx, snap, prev, action, result)
    # if state became ACTIVE due dispatch keep active flag? next tick verifies; leave state as is
    atomic_write_json(ctx["state_dir"] / STATE_FILE, new_state)
    record_metric(ctx, snap, action, result)
    return snap, new_state


def apply_control(state_dir: Path, status: str, reason: str):
    ctrl = {"status": status, "reason": reason, "updated_at": iso_ms(utc_now_ms())}
    atomic_write_json(state_dir / CONTROL_FILE, ctrl)
    print(json.dumps(ctrl, indent=2))


def print_snapshot(snap, state=None):
    out = {
        "session_id": snap.get("session_id"),
        "state": snap.get("state"),
        "reason": snap.get("reason"),
        "planned_action": snap.get("planned_action"),
        "active": snap.get("active"),
        "inbox_pending": snap.get("inbox_pending"),
        "jobs": snap.get("jobs"),
        "goal": snap.get("goal"),
        "allowance": snap.get("allowance"),
        "context": snap.get("context"),
        "checkpoint": snap.get("checkpoint"),
        "plan": "DRY-RUN: no action taken (use --act to execute authorized continuation)" if True else "",
    }
    print(json.dumps(out, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--session", default=os.environ.get("OPENCODE_SESSION_ID"))
    ap.add_argument("--project-dir", default=str(ROOT))
    ap.add_argument("--service-json", default=str(DEFAULT_SERVICE))
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--state-dir", default=str(DEFAULT_STATE_DIR))
    ap.add_argument("--checkpoint-file", default=str(DEFAULT_CHECKPOINT))
    ap.add_argument("--action", choices=["status", "tick", "loop", "pause", "resume", "stop", "finish_current"], default="status")
    ap.add_argument("--reason", default="")
    ap.add_argument("--act", action="store_true", help="execute continuation/goal-resume actions")
    ap.add_argument("--resume-goal", action="store_true", help="allow native paused-goal resume attempt")
    ap.add_argument("--allow-goal-resume", action="store_true", help="second explicit gate for goal resume command")
    ap.add_argument("--renew-goal-limits", action="store_true", help="allow safe /goal resume renewal for paused round-limit goals")
    ap.add_argument("--ensure-service", action="store_true", help="start OpenCode background service if local API unavailable")
    ap.add_argument("--opencode-cmd", default=str(Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / "npm" / "opencode.cmd"))
    ap.add_argument("--opencode-config-dir", default=str(Path.home() / ".config" / "opencode"))
    ap.add_argument("--service-wait-seconds", type=int, default=30)
    ap.add_argument("--interval", type=int, default=45)
    ap.add_argument("--max-ticks", type=int, default=0)
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--stall-timeout", type=int, default=1800)
    ap.add_argument("--min-continue-seconds", type=int, default=600)
    ap.add_argument("--max-continues-per-hour", type=int, default=4)
    ap.add_argument("--max-consecutive-failures", type=int, default=5)
    ap.add_argument("--backoff-base-seconds", type=int, default=60)
    ap.add_argument("--backoff-max-seconds", type=int, default=3600)
    ap.add_argument("--job-stale-hours", type=float, default=6.0)
    ap.add_argument("--lock-stale-seconds", type=int, default=900)
    ap.add_argument("--continuation-text", default=(
        "Resume the existing autonomous research from its current checkpoint. "
        "Preserve active experiments, apply the established research and reliability protocols, "
        "and execute the next evidence-supported action. Do not stop merely because an individual "
        "experiment or research phase has completed."
    ))
    args = ap.parse_args()
    state_dir = Path(args.state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)

    if args.action in ("pause", "resume", "stop", "finish_current"):
        status = {"pause": "paused", "resume": "active", "stop": "stopped",
                  "finish_current": "finish_current"}[args.action]
        apply_control(state_dir, status, args.reason or f"user_{args.action}")
        return 0
    if not args.session:
        raise SystemExit("--session or OPENCODE_SESSION_ID is required")
    ctx = {
        "api": Api(Path(args.service_json), args.project_dir),
        "session": args.session, "db": Path(args.db), "state_dir": state_dir,
        "checkpoint": Path(args.checkpoint_file), "stall_timeout": args.stall_timeout,
        "job_stale_hours": args.job_stale_hours, "project_dir": args.project_dir,
        "renew_goal_limits": args.renew_goal_limits,
    }
    prev = load_json(state_dir / STATE_FILE, {})
    if args.action == "status":
        snap = inspect(ctx, prev)
        print_snapshot(snap)
        return 0
    if args.action == "tick":
        lock, err = acquire_lock(state_dir, args.lock_stale_seconds)
        if not lock:
            print(json.dumps({"ok": False, "skipped": "lock", "reason": err}, indent=2))
            return 0
        try:
            prev = load_json(state_dir / STATE_FILE, {})
            snap, st = tick(args, ctx, prev)
            print(json.dumps({
                "ok": True, "state": st["state"], "reason": st["reason"],
                "last_action": st["last_action"], "action_result": st["action_result"],
                "state_file": str(state_dir / STATE_FILE),
            }, indent=2))
            return 0
        finally:
            release_lock(lock)
    # loop
    tick_no = 0
    while True:
        lock, err = acquire_lock(state_dir, args.lock_stale_seconds)
        if not lock:
            print(json.dumps({"skipped": "lock", "reason": err}), flush=True)
        else:
            try:
                prev = load_json(state_dir / STATE_FILE, {})
                snap, st = tick(args, ctx, prev)
                print(json.dumps({"state": st["state"], "reason": st["reason"], "last_action": st["last_action"]}), flush=True)
            finally:
                release_lock(lock)
        tick_no += 1
        if args.once or (args.max_ticks and tick_no >= args.max_ticks):
            break
        time.sleep(max(1, args.interval))
    return 0


if __name__ == "__main__":
    sys.exit(main())
