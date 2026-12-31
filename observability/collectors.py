"""Read-only deterministic collectors for the Mitsake observability dashboard.

Only localhost documented OpenCode HTTP endpoints, read-only SQLite, local files,
Git/checkpoint records, and read-only OS process queries are used. No model
inference endpoints are called. Errors preserve last known data and mark stale.
"""
from __future__ import annotations

import base64
import collections
import importlib.util
import json
import os
import re
import sqlite3
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from parsers import (
    attribution_for_process, classify_outcome, config_signature_key, excerpt,
    extract_experiment_ids_from_command, extract_experiment_record, extract_metrics,
    estimate_axxx_completion, eta_from_completion_times, first_heading, iso_from_ms, iso_from_ns,
    outcome_tone, parse_active_project, parse_chunked_panel_run, parse_closeout_markdown, parse_job_command_features,
    parse_jsonl_objects, parse_preregistration, process_category, redact,
    split_markdown_sections,
)

ROOT = Path(__file__).resolve().parents[1]
RESEARCH_DIR = ROOT / "docs" / "research"
FOUNDATION_DIR = RESEARCH_DIR / "foundation"
PERSISTENCE_DIR = RESEARCH_DIR / "persistence"
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
EXPERIMENTS_DIR = VAULT / "experiments"
EXPERIMENTS_JSONL = RESEARCH_DIR / "EXPERIMENTS.jsonl"
EXPERIMENT_TREE_PATH = RESEARCH_DIR / "orchestration" / "experiment_tree.json"
TASK_MD = ROOT / "TASK.md"
CHECKPOINT = RESEARCH_DIR / "SESSION_CHECKPOINT.md"
HISTORY_BACKLOG = VAULT / "HYPOTHESIS_BACKLOG.md"
NEGATIVE_RESULTS = RESEARCH_DIR / "NEGATIVE_RESULTS.md"
CHAMPION_REGISTRY = VAULT / "CHAMPION_REGISTRY.md"
OPENCODE_SERVICE = Path(os.environ.get("OBSERVABILITY_SERVICE_JSON", str(Path.home() / ".local" / "state" / "opencode" / "service.json")))
OPENCODE_DB = Path(os.environ.get("OBSERVABILITY_DB", str(Path.home() / ".local" / "share" / "opencode" / "opencode.db")))
RUNTIME_DIR = Path(__file__).resolve().parent / "runtime"
ALLOWANCE_HISTORY = RUNTIME_DIR / "allowance_history.jsonl"

ACTIVE_JOB_STATUSES = {"running", "pending", "queued", "starting", "in_progress"}


def _experiment_number(value):
    m = re.search(r"(\d+)", str(value or ""))
    return int(m.group(1)) if m else -1


def audit_failure_reasons(audit):
    s = (audit or {}).get("summary") or {}
    reasons = []
    for k in ("ok", "pass", "passed"):
        if s.get(k) is False:
            reasons.append(f"{k}=false")
    for k in ("status", "stage", "verdict", "result"):
        val = str(s.get(k) or "").lower()
        if any(tok in val for tok in ("fail", "error", "abort", "integrity_stop", "reject")):
            reasons.append(f"{k}={s.get(k)}")
    cnt = s.get("integrity_errors_count")
    if isinstance(cnt, (int, float)) and cnt > 0:
        reasons.append(f"integrity_errors={int(cnt)}")
    return reasons


def exit_failure_reasons(exit_item):
    s = (exit_item or {}).get("summary") or {}
    code = s.get("exit_code")
    if isinstance(code, (int, float)) and code != 0:
        return [f"exit_code={code}"]
    if isinstance(code, str) and code.strip() not in ("", "0"):
        return [f"exit_code={code}"]
    for k in ("status", "verdict"):
        val = str(s.get(k) or "").lower()
        if any(tok in val for tok in ("fail", "error", "abort")):
            return [f"{k}={s.get(k)}"]
    return []


def now_ms():
    return int(time.time() * 1000)


def now_s():
    return time.time()


def atomic_json_write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


class CollectorMeta:
    def __init__(self, name, interval):
        self.name = name
        self.interval = interval
        self.last_attempt_ms = None
        self.last_success_ms = None
        self.error = None
        self.last_duration_ms = None
        self.stale = True

    def health(self, stale_after_s=None):
        age = None if self.last_success_ms is None else round((now_ms() - self.last_success_ms) / 1000.0, 1)
        stale = self.stale
        if stale_after_s is not None and (age is None or age > stale_after_s):
            stale = True
        return {
            "collector": self.name,
            "healthy": self.error is None and not stale,
            "stale": stale,
            "last_attempt": iso_from_ms(self.last_attempt_ms),
            "last_success": iso_from_ms(self.last_success_ms),
            "age_seconds": age,
            "last_duration_ms": self.last_duration_ms,
            "error": self.error,
            "interval_seconds": self.interval,
        }


class BaseCollector:
    def __init__(self, name, interval, stale_after_s=30):
        self.name = name
        self.interval = interval
        self.stale_after_s = stale_after_s
        self.meta = CollectorMeta(name, interval)
        self.data = None
        self.lock = threading.RLock()
        self.next_due = 0.0

    def due(self, t=None):
        return (t if t is not None else time.monotonic()) >= self.next_due

    def collect(self):
        raise NotImplementedError

    def run_collect(self):
        start = time.monotonic()
        self.meta.last_attempt_ms = now_ms()
        try:
            data = self.collect()
            with self.lock:
                self.data = data
                self.meta.last_success_ms = now_ms()
                self.meta.error = None
                self.meta.stale = False
        except Exception as exc:
            self.meta.error = f"{type(exc).__name__}: {exc}"
            self.meta.stale = True
        finally:
            self.meta.last_duration_ms = round((time.monotonic() - start) * 1000, 1)
            self.next_due = time.monotonic() + self.interval
        return self.get_data()

    def get_data(self):
        with self.lock:
            return self.data

    def health(self):
        return self.meta.health(self.stale_after_s)


class DirCache:
    """Cached directory listing to avoid recursively/scanning 10k files often."""

    def __init__(self, path: Path, ttl=15.0):
        self.path = path
        self.ttl = ttl
        self._lock = threading.Lock()
        self._entries = []
        self._at = 0.0
        self._error = None

    def entries(self, force=False):
        with self._lock:
            t = time.monotonic()
            if force or t - self._at > self.ttl or (not self._entries and self._at == 0):
                out = []
                err = None
                try:
                    for e in os.scandir(self.path):
                        if not e.is_file():
                            continue
                        st = e.stat()
                        out.append({"name": e.name, "path": str(Path(e.path)), "size": st.st_size, "mtime_ms": int(st.st_mtime * 1000)})
                except Exception as exc:
                    err = f"{type(exc).__name__}: {exc}"
                if err is None:
                    self._entries = out
                    self._at = t
                self._error = err
            return list(self._entries), self._error


class JsonFileCache:
    def __init__(self, ttl=5.0):
        self.ttl = ttl
        self._lock = threading.Lock()
        self._cache = {}

    def read(self, path: Path | str, max_bytes=2_000_000):
        p = Path(path)
        key = (str(p), int(max_bytes))
        with self._lock:
            t = time.monotonic()
            try:
                st = p.stat()
                sig = (st.st_mtime_ns, st.st_size)
            except Exception as exc:
                self._cache[key] = {"sig": None, "mtime": t, "error": f"{type(exc).__name__}: {exc}", "value": None}
                return None, f"{type(exc).__name__}: {exc}", None
            old = self._cache.get(key)
            if old and old.get("sig") == sig and (t - old.get("mtime", 0)) < self.ttl:
                return old.get("value"), old.get("error"), st.st_mtime_ns
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
                val = text[:max_bytes]
                err = None
            except Exception as exc:
                val = None
                err = f"{type(exc).__name__}: {exc}"
            self._cache[key] = {"sig": sig, "mtime": t, "value": val, "error": err}
            return val, err, st.st_mtime_ns


class ServiceConfig:
    """Infrastructure endpoints; main research session is discovered from state."""

    def __init__(self):
        self.root = ROOT
        self.service_json = OPENCODE_SERVICE
        self.db = OPENCODE_DB
        self.harness_session_id = os.environ.get("OBSERVABILITY_HARNESS_SESSION_ID") or os.environ.get("OPENCODE_SESSION_ID")
        self.port = int(os.environ.get("OBSERVABILITY_PORT", "8787"))
        self.host = os.environ.get("OBSERVABILITY_HOST", "127.0.0.1")

    def load_service(self):
        svc = json.loads(self.service_json.read_text(encoding="utf-8"))
        return {"url": svc["url"].rstrip("/"), "password": svc["password"]}

    def api_request(self, method, path, body=None, timeout=10):
        svc = self.load_service()
        auth = "Basic " + base64.b64encode(("opencode:" + svc["password"]).encode()).decode()
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(svc["url"] + path, method=method, data=data,
                                     headers={"Authorization": auth, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                text = r.read().decode("utf-8", "replace")
                return r.status, (json.loads(text) if text else None)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")[:1000]
        except Exception as e:
            return None, f"{type(e).__name__}: {e}"

    def main_session_id(self):
        p = PERSISTENCE_DIR / "EXECUTION_STATE.json"
        try:
            st = json.loads(p.read_text(encoding="utf-8"))
            sid = st.get("session_id")
            if sid:
                return sid, str(p)
        except Exception:
            pass
        env = os.environ.get("OBSERVABILITY_MAIN_SESSION_ID")
        if env:
            return env, "OBSERVABILITY_MAIN_SESSION_ID"
        return None, None


# ---------------------------------------------------------------------------
# Runtime / OpenCode state
# ---------------------------------------------------------------------------
class RuntimeCollector(BaseCollector):
    def __init__(self, cfg: ServiceConfig):
        super().__init__("runtime", interval=4, stale_after_s=20)
        self.cfg = cfg
        self._db_lock = threading.Lock()

    def _db_goal(self, sid):
        if not self.cfg.db.exists():
            return None, "opencode_db_missing"
        key = "plugin:" + "".join(f"{ord(c):04x}" for c in "opencode.goal") + ":session:" + sid
        try:
            con = sqlite3.connect(f"file:{self.cfg.db}?mode=ro", uri=True, timeout=3)
            row = con.execute("select value from kv where key=?", (key,)).fetchone()
            con.close()
            return (json.loads(row[0]) if row else None), None
        except Exception as exc:
            return None, f"{type(exc).__name__}: {exc}"

    def _db_state(self, sid):
        out = {}
        if not self.cfg.db.exists():
            return {"error": "opencode_db_missing"}
        try:
            con = sqlite3.connect(f"file:{self.cfg.db}?mode=ro", uri=True, timeout=3)
            row = con.execute("select id,title,model,tokens_input,tokens_output,tokens_reasoning,tokens_cache_read,tokens_cache_write,time_created,time_updated,time_busy FROM session_v2 where id=?", (sid,)).fetchone()
            if row:
                out["session_row"] = {
                    "id": row[0], "title": row[1], "model": row[2],
                    "tokens": {"input": row[3], "output": row[4], "reasoning": row[5], "cache_read": row[6], "cache_write": row[7]},
                    "time_created": row[8], "time_updated": row[9], "time_busy": row[10],
                }
            msgs = con.execute(
                "select type,seq,time_created,data from session_message where session_id=? order by seq desc limit 20", (sid,)
            ).fetchall()
            latest_by_type = {}
            recent = []
            for typ, seq, tc, data in msgs:
                try:
                    d = json.loads(data)
                except Exception:
                    d = {}
                rec = {"type": typ, "seq": seq, "time_created": tc, "time": iso_from_ms(tc)}
                if typ == "assistant":
                    rec["finish"] = d.get("finish")
                    rec["tokens"] = d.get("tokens")
                    rec["tool_names"] = [p.get("name") for p in (d.get("content") or []) if isinstance(p, dict) and p.get("type") in ("tool", "tool-call")][:8]
                elif typ in ("synthetic", "user", "system"):
                    rec["text_preview"] = redact(d.get("text") or (d.get("payload") or {}).get("text") or "", 180)
                recent.append(rec)
                latest_by_type.setdefault(typ, rec)
            out["latest_by_type"] = latest_by_type
            out["recent_messages"] = recent
            # jobs for main session (recent)
            jobs = con.execute(
                "select notification_id,id,session_id,child_session_id,kind,title,status,output,error,recovery,time_created,time_updated "
                "from job where session_id=? order by time_created desc limit 30", (sid,)
            ).fetchall()
            out["jobs"] = [{
                "notification_id": r[0], "id": r[1], "session_id": r[2], "child_session_id": r[3],
                "kind": r[4], "title": redact(r[5], 300), "status": r[6],
                "output": redact(r[7], 200) if r[7] else None,
                "error": redact(r[8], 200) if r[8] else None,
                "recovery_preview": redact(r[9], 300) if r[9] else None,
                "time_created": r[10], "time_updated": r[11],
            } for r in jobs]
            con.close()
        except Exception as exc:
            out["error"] = f"{type(exc).__name__}: {exc}"
        return out

    def collect(self):
        sid, sid_source = self.cfg.main_session_id()
        if not sid:
            raise RuntimeError("main session id unavailable (supervisor state and env absent)")
        prev = self.get_data() or {}
        data = {
            "session_id": sid, "session_id_source": sid_source,
            "api": {"ok": False, "error": None},
            "active": prev.get("active") if isinstance(prev.get("active"), dict) else None,
            "inbox": prev.get("inbox") if isinstance(prev.get("inbox"), dict) else None,
            "session": prev.get("session"),
        }
        # API read-only status calls
        st, active = self.cfg.api_request("GET", "/api/session/active")
        api_errors = []
        if st == 200 and isinstance(active, dict):
            data["active"] = active.get("data") or {}
            data["api"]["ok"] = True
        else:
            api_errors.append(f"active:{st}")
        st, session = self.cfg.api_request("GET", f"/api/session/{sid}")
        if st == 200 and isinstance(session, dict) and session.get("data"):
            data["session"] = session["data"]
        else:
            api_errors.append(f"session:{st}")
        st, inbox = self.cfg.api_request("GET", f"/api/session/{sid}/inbox")
        if st == 200 and isinstance(inbox, dict):
            items = []
            for it in (inbox.get("data") or []):
                items.append({
                    "id": it.get("id"), "type": it.get("type"), "delivery": it.get("delivery"),
                    "created": iso_from_ms((it.get("time") or {}).get("created")),
                    "text_preview": redact((it.get("payload") or {}).get("text") or "", 160),
                })
            data["inbox"] = {"count": len(items), "items": items[:10]}
        else:
            api_errors.append(f"inbox:{st}")
        if api_errors:
            data["api"]["error"] = "; ".join(api_errors)
        db = self._db_state(sid)
        data["db"] = db
        goal, gerr = self._db_goal(sid)
        data["goal"] = {"state": goal, "error": gerr, "source": "opencode.db kv opencode.goal"}
        data["collected_at"] = iso_from_ms(now_ms())
        return data


# ---------------------------------------------------------------------------
# Context / cache / allowance
# ---------------------------------------------------------------------------
class ContextCollector(BaseCollector):
    def __init__(self, cfg: ServiceConfig):
        super().__init__("context", interval=10, stale_after_s=45)
        self.cfg = cfg

    def collect(self):
        sid, _ = self.cfg.main_session_id()
        if not sid:
            raise RuntimeError("main session id unavailable")
        st, u = self.cfg.api_request("GET", f"/api/experimental/session/{sid}/context/usage", timeout=15)
        if st != 200 or not isinstance(u, dict):
            raise RuntimeError(f"context usage API status {st}: {str(u)[:160]}")
        d = u.get("data") or {}
        w = d.get("window") or {}
        c = d.get("cache") or {}
        last = c.get("last") or {}
        sess = c.get("session") or {}

        def hit(inp, cr, cw):
            dnom = (inp or 0) + (cr or 0) + (cw or 0)
            return round(100.0 * (cr or 0) / dnom, 4) if dnom else None
        measured, limit = w.get("measured"), w.get("limit")
        est = d.get("estimatedTotal")
        prompt = d.get("prompt") or {}
        buckets = [{"id": b.get("id"), "tokens": b.get("tokens"), "count": b.get("count")} for b in (d.get("buckets") or [])]
        return {
            "measured": measured, "estimated_total": est, "limit": limit,
            "utilization_pct": round(100.0 * est / limit, 2) if limit and est is not None else None,
            "measured_pct": round(100.0 * measured / limit, 2) if limit and measured is not None else None,
            "compaction_trigger": w.get("compactionTrigger"), "reserve": w.get("reserve"),
            "compaction_count": d.get("compactionCount"), "compacted": d.get("compacted"),
            "last_output": w.get("lastOutput"), "last_reasoning": w.get("lastReasoning"),
            "cache": {
                "last": {"input": last.get("input"), "cache_read": last.get("cacheRead"), "cache_write": last.get("cacheWrite"),
                         "hit_pct": hit(last.get("input"), last.get("cacheRead"), last.get("cacheWrite"))},
                "session": {"input": sess.get("input"), "cache_read": sess.get("cacheRead"), "cache_write": sess.get("cacheWrite"),
                            "hit_pct": hit(sess.get("input"), sess.get("cacheRead"), sess.get("cacheWrite")),
                            "misses": c.get("misses")},
            },
            "prompt": {
                "system_tokens": sum(int(x.get("tokens") or 0) for x in (prompt.get("system") or [])),
                "tool_tokens": sum(int(x.get("tokens") or 0) for x in (prompt.get("tools") or [])),
                "buckets": buckets,
            },
            "collected_at": iso_from_ms(now_ms()),
            "source": f"/api/experimental/session/{sid}/context/usage",
        }


class AllowanceCollector(BaseCollector):
    def __init__(self, cfg: ServiceConfig):
        super().__init__("allowance", interval=30, stale_after_s=120)
        self.cfg = cfg
        self._last_append = 0.0

    def _record_history(self, go):
        try:
            RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
            t = time.time()
            if t - self._last_append < 60 and ALLOWANCE_HISTORY.exists():
                return
            self._last_append = t
            row = {"timestamp_ms": int(t * 1000), "go": {}}
            for m in ("rolling", "weekly", "monthly"):
                sec = (go or {}).get(m) or {}
                if sec:
                    row["go"][m] = {"percent": sec.get("percent"), "limited": sec.get("limited"), "resetsAt": sec.get("resetsAt")}
            with ALLOWANCE_HISTORY.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            # keep file bounded to ~7 days
            lines = ALLOWANCE_HISTORY.read_text(encoding="utf-8", errors="replace").splitlines()
            if len(lines) > 20000:
                ALLOWANCE_HISTORY.write_text("\n".join(lines[-15000:]) + "\n", encoding="utf-8")
        except Exception:
            pass

    def _project(self, go):
        out = {}
        try:
            if not ALLOWANCE_HISTORY.exists():
                return out
            rows = []
            for line in ALLOWANCE_HISTORY.read_text(encoding="utf-8", errors="replace").splitlines()[-3000:]:
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                    if isinstance(obj, dict):
                        rows.append(obj)
                except Exception:
                    continue
            cutoff = now_ms() - 24 * 3600 * 1000
            rows = [r for r in rows if (r.get("timestamp_ms") or 0) >= cutoff]
            if len(rows) < 2:
                return out
            for m in ("rolling", "weekly", "monthly"):
                pts = []
                for r in rows:
                    v = ((r.get("go") or {}).get(m) or {}).get("percent")
                    if isinstance(v, (int, float)):
                        pts.append((r["timestamp_ms"], float(v)))
                if len(pts) < 2:
                    continue
                t0, p0 = pts[0]
                t1, p1 = pts[-1]
                hours = (t1 - t0) / 3600000.0
                rate = ((p1 - p0) / hours) if hours > 0 else None
                out[m] = {
                    "rate_pct_per_hour": round(rate, 4) if rate is not None else None,
                    "eta_hours_to_100": round(max(0.0, 100.0 - p1) / rate, 2) if rate and rate > 0 else None,
                    "sample_window_hours": round(hours, 3), "samples": len(pts),
                }
        except Exception:
            pass
        return out

    def collect(self):
        q = urllib.parse.urlencode({"location[directory]": str(ROOT)})
        st, limits = self.cfg.api_request("GET", f"/api/experimental/usage/limits?{q}", timeout=15)
        if st != 200 or not isinstance(limits, dict):
            raise RuntimeError(f"usage limits API status {st}: {str(limits)[:160]}")
        data = limits.get("data") or {}
        go = data.get("go") or {}
        self._record_history(go)
        meters = {}
        for m in ("rolling", "weekly", "monthly"):
            sec = go.get(m) or {}
            if sec:
                reset = sec.get("resetsAt")
                meters[m] = {
                    "percent": sec.get("percent"), "limited": sec.get("limited"),
                    "resets_at": iso_from_ms(reset),
                    "resets_in_seconds": round(max(0, reset - now_ms()) / 1000.0, 1) if reset else None,
                }
        return {"meters": meters, "budgets": data.get("budgets"), "workspace": data.get("workspace"),
                "projection": self._project(go), "collected_at": iso_from_ms(now_ms()),
                "semantics": "provider-reported percentages; list prices are not allowance accounting"}


# ---------------------------------------------------------------------------
# Process telemetry (read-only CIM query, sampled CPU)
# ---------------------------------------------------------------------------
class ProcessCollector(BaseCollector):
    NAMES = ["python.exe", "powershell.exe", "macondo-zig.exe", "opencode.exe", "opencode-pty.exe", "cargo.exe", "rustc.exe", "cmd.exe", "wscript.exe", "node.exe"]

    def __init__(self, cfg: ServiceConfig):
        super().__init__("processes", interval=10, stale_after_s=40)
        self.cfg = cfg
        self._prev_cpu = {}
        self._prev_sample_t = None
        self._recent_ended = []
        self._own_pid = os.getpid()

    def _query(self):
        names = " OR ".join(f"Name='{n}'" for n in self.NAMES)
        ps = (
            "$ErrorActionPreference='Stop';"
            f"$p=Get-CimInstance Win32_Process -Filter \"{names}\" | Select-Object ProcessId,ParentProcessId,Name,CreationDate,CommandLine,WorkingSetSize,UserModeTime,KernelModeTime;"
            "if($p){$p|ConvertTo-Json -Compress -Depth 3}"
        )
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        r = subprocess.run(["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", ps],
                           capture_output=True, text=True, timeout=18, creationflags=flags)
        if r.returncode != 0:
            raise RuntimeError(f"process query failed: {(r.stderr or r.stdout or '').strip()[:200]}")
        txt = (r.stdout or "").strip()
        if not txt:
            return []
        # Windows PowerShell 5.1 ConvertTo-Json can emit raw C0 control
        # characters inside CommandLine strings (for example from process
        # arguments containing control bytes). Strict JSON rejects these even
        # though PowerShell produced a single valid object; tolerate raw
        # control characters inside strings rather than failing the collector.
        try:
            obj = json.loads(txt, strict=False)
        except json.JSONDecodeError:
            cleaned = "".join(
                (f"\\u{ord(c):04x}" if ord(c) < 32 and c not in "\t\n\r" else c)
                for c in txt
            )
            obj = json.loads(cleaned, strict=False)
        return obj if isinstance(obj, list) else [obj]

    @staticmethod
    def _creation_ms(v):
        if isinstance(v, (int, float)):
            return int(v)
        s = str(v or "")
        m = re.search(r"/Date\((\d+)", s)
        if m:
            return int(m.group(1))
        try:
            return int(time.mktime(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")) * 1000)
        except Exception:
            return None

    def collect(self):
        t = time.time()
        raw = self._query()
        current = {}
        for p in raw:
            pid = p.get("ProcessId")
            if pid == self._own_pid:
                continue
            name = p.get("Name") or ""
            ppid = p.get("ParentProcessId")
            # ignore our own PowerShell query child (direct child of dashboard server)
            if ppid == self._own_pid and name.lower() == "powershell.exe":
                continue
            creation_ms = self._creation_ms(p.get("CreationDate"))
            cmd = p.get("CommandLine") or ""
            key = f"{pid}:{creation_ms}"
            cpu_sec = ((p.get("UserModeTime") or 0) + (p.get("KernelModeTime") or 0)) / 1e7
            item = {
                "pid": pid, "ppid": ppid, "name": name, "creation_ms": creation_ms,
                "key": key, "command_full": cmd, "command": redact(cmd, 500),
                "working_set_bytes": p.get("WorkingSetSize"), "cpu_seconds": round(cpu_sec, 3),
                "category": process_category(name, cmd),
            }
            current[key] = item
        cpu_pct = {}
        if self._prev_sample_t is not None:
            dt = max(0.05, t - self._prev_sample_t)
            for key, item in current.items():
                prev = self._prev_cpu.get(key)
                if prev is not None:
                    cpu_pct[key] = round(100.0 * max(0.0, item["cpu_seconds"] - prev) / dt, 1)
        prev_keys = set(self._prev_cpu.keys())
        for key in prev_keys - set(current.keys()):
            self._recent_ended.append({"key": key, "last_seen": iso_from_ms(now_ms()), "observed": "process disappeared (exit code not observed by process collector)"})
        self._recent_ended = self._recent_ended[-25:]
        self._prev_cpu = {k: v["cpu_seconds"] for k, v in current.items()}
        self._prev_sample_t = t
        procs = []
        for key, item in current.items():
            item = dict(item)
            item["cpu_percent"] = cpu_pct.get(key)
            item["start_time"] = iso_from_ms(item.get("creation_ms"))
            item["elapsed_seconds"] = round(max(0.0, t - (item["creation_ms"] or now_ms()) / 1000.0), 1) if item.get("creation_ms") else None
            procs.append(item)
        procs.sort(key=lambda x: (x.get("cpu_percent") or -1, x.get("working_set_bytes") or 0), reverse=True)
        tier2_chunks = None
        for item in procs:
            run = parse_chunked_panel_run(item.get("command_full") or item.get("command"))
            if not run:
                continue
            out = Path(run["out_dir"])
            try:
                completed = sum(1 for _ in out.glob("*_panel.json")) if out.is_dir() else 0
            except OSError:
                completed = None
            tier2_chunks = {
                "pid": item.get("pid"), "clusters": run["clusters"],
                "chunk_clusters": run["chunk_clusters"], "chunks_per_arm": run["chunks_per_arm"],
                "total_chunks": run["total_chunks"], "completed_chunks": completed,
                "running": completed is not None and completed < run["total_chunks"],
            }
            break
        return {
            "processes": procs, "recent_ended": list(self._recent_ended), "tier2_chunks": tier2_chunks,
            "collected_at": iso_from_ms(now_ms()), "sample_time_s": t,
            "gpu": {"available": False, "reason": "no supported local GPU telemetry configured"},
            "source": "Win32_Process read-only query (PowerShell/CIM), sampled CPU delta",
        }


# ---------------------------------------------------------------------------
# Progress file tracker + Experiment lifecycle
# ---------------------------------------------------------------------------
class ProgressTracker:
    def __init__(self):
        self.offset = 0
        self.pending = b""
        self.size = None
        self.mtime_ms = None
        self.missing = False
        self.file_identity = None
        self.reset_stats()

    def reset_stats(self):
        self.record_counts = collections.Counter()
        self.panel = {}
        self.completed = 0
        self.started = 0
        self.errors = 0
        self.error_messages = []
        self.completion_times = []
        self.wall_times = []
        self.last_game_index = None
        self.last_record_time = None
        self.malformed = 0
        self.issues = []
        self.first_record_time = None
        self.experiment_ids = set()
        self.last_spread = None
        self.last_row_summary = None

    def _apply(self, obj):
        rt = obj.get("record_type") or obj.get("type") or "unknown"
        self.record_counts[rt] += 1
        eid = obj.get("experiment_id")
        if eid:
            self.experiment_ids.add(eid)
        ts_ns = obj.get("completed_unix_ns") or obj.get("started_unix_ns") or obj.get("timestamp_ns")
        if ts_ns is not None:
            s = float(ts_ns) / 1e9
            self.last_record_time = s
            if self.first_record_time is None or s < self.first_record_time:
                self.first_record_time = s
        if rt == "panel_start":
            self.panel = {
                "experiment_id": eid, "games": obj.get("games"), "opponent_id": obj.get("opponent_id"),
                "opponent_version": obj.get("opponent_version"), "base_seed": obj.get("base_seed"),
                "started_unix_ns": obj.get("started_unix_ns"),
            }
        elif rt == "game_start":
            self.started += 1
        elif rt == "game_complete":
            self.completed += 1
            if obj.get("game_index") is not None:
                self.last_game_index = obj.get("game_index")
            cns = obj.get("completed_unix_ns")
            if cns is not None:
                self.completion_times.append(float(cns) / 1e9)
            row = obj.get("row") or {}
            if isinstance(row, dict):
                ws = row.get("wall_seconds")
                if isinstance(ws, (int, float)) and ws > 0:
                    self.wall_times.append(float(ws))
                if row.get("spread_search") is not None:
                    self.last_spread = row.get("spread_search")
                self.last_row_summary = {"seed": row.get("seed"), "spread_search": row.get("spread_search"),
                                         "wall_seconds": ws, "end_reason": row.get("end_reason"), "truncated": row.get("truncated")}
        elif "error" in rt.lower() or "fail" in rt.lower():
            self.errors += 1
            if len(self.error_messages) < 5:
                self.error_messages.append(redact(obj.get("error") or obj.get("message") or json.dumps(obj)[:240], 240))

    def update(self, path: Path):
        try:
            st = path.stat()
        except FileNotFoundError:
            self.missing = True
            return self
        except Exception as exc:
            self.missing = True
            if len(self.issues) < 8:
                self.issues.append({"path": str(path), "error": str(exc)})
            return self
        self.missing = False
        size = st.st_size
        mtime_ms = int(st.st_mtime * 1000)
        # Replace/rename rotation can produce a larger file at the same path;
        # detect it by filesystem identity so we do not resume at a stale byte
        # offset and undercount the new run.
        identity = (getattr(st, "st_dev", 0), getattr(st, "st_ino", 0))
        if not identity[1]:
            identity = None
        if identity is not None:
            if self.file_identity is not None and identity != self.file_identity:
                self.offset = 0
                self.pending = b""
                self.reset_stats()
            self.file_identity = identity
        # size / mtime rotation / truncation detection
        if self.size is not None and (size < self.size or (self.mtime_ms and mtime_ms < self.mtime_ms - 5000)):
            self.offset = 0
            self.pending = b""
            self.reset_stats()
        if self.size == size and self.mtime_ms == mtime_ms:
            return self
        try:
            with path.open("rb") as f:
                f.seek(self.offset)
                chunk = f.read()
            self.offset += len(chunk)
            self.size = size
            self.mtime_ms = mtime_ms
        except Exception as exc:
            if len(self.issues) < 8:
                self.issues.append({"path": str(path), "error": str(exc)})
            return self
        buf = self.pending + chunk
        lines = buf.split(b"\n")
        self.pending = lines.pop() if lines else b""
        if len(self.pending) > 5_000_000:
            self.issues.append({"path": str(path), "error": "partial line buffer exceeded 5MB; reset pending"})
            self.pending = b""
        for raw in lines:
            if not raw.strip():
                continue
            try:
                obj = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                self.malformed += 1
                if len(self.issues) < 8:
                    self.issues.append({"line_error": str(exc)[:120], "preview": raw[:80].decode("utf-8", "replace")})
                continue
            if isinstance(obj, dict):
                self._apply(obj)
        return self

    def summary(self):
        return {
            "completed": self.completed, "started": self.started, "errors": self.errors,
            "error_messages": self.error_messages, "expected": self.panel.get("games"),
            "panel": self.panel, "record_counts": dict(self.record_counts),
            "malformed_lines": self.malformed, "issues": self.issues[:5],
            "last_game_index": self.last_game_index,
            "first_record_time": iso_from_ns(self.first_record_time * 1e9) if self.first_record_time else None,
            "last_record_time": iso_from_ms(self.last_record_time * 1000) if self.last_record_time else None,
            "last_row_summary": self.last_row_summary, "missing": self.missing,
            "completion_times": self.completion_times[-40:], "wall_times": self.wall_times[-40:],
        }


class ExperimentCollector(BaseCollector):
    def __init__(self, cfg: ServiceConfig, dir_cache: DirCache, json_cache: JsonFileCache):
        super().__init__("experiments", interval=3, stale_after_s=20)
        self.cfg = cfg
        self.dir_cache = dir_cache
        self.json_cache = json_cache
        self.trackers = {}

    def _jobs(self, sid):
        if not self.cfg.db.exists():
            return [], "opencode_db_missing"
        try:
            con = sqlite3.connect(f"file:{self.cfg.db}?mode=ro", uri=True, timeout=3)
            rows = con.execute(
                "select id,session_id,kind,title,status,output,error,recovery,time_created,time_updated "
                "from job where session_id=? order by time_created desc limit 30", (sid,)
            ).fetchall()
            con.close()
        except Exception as exc:
            return [], f"{type(exc).__name__}: {exc}"
        jobs = []
        for r in rows:
            cmd = None
            meta = None
            try:
                meta = json.loads(r[7]) if r[7] else None
                if isinstance(meta, dict):
                    cmd = meta.get("command")
            except Exception:
                pass
            jobs.append({
                "id": r[0], "session_id": r[1], "kind": r[2], "title": redact(r[3] or cmd or "", 400),
                "status": r[4], "output_preview": redact(r[5], 200) if r[5] else None,
                "error_preview": redact(r[6], 300) if r[6] else None,
                "time_created": r[8], "time_updated": r[9],
                "command_full": cmd or r[3] or "", "shell_id": (meta or {}).get("shellID") if isinstance(meta, dict) else None,
            })
        return jobs, None

    def _recent_records(self):
        txt, err, _ = self.json_cache.read(EXPERIMENTS_JSONL, max_bytes=2_000_000)
        if err or txt is None:
            return [], [{"file": str(EXPERIMENTS_JSONL), "error": err}]
        objs, issues = parse_jsonl_objects(txt)
        recs = [extract_experiment_record(o, i) for i, o in enumerate(objs) if o.get("experiment") or o.get("id") or o.get("experiment_id")]
        return recs, issues

    def _axxx_completion(self):
        txt, err, _ = self.json_cache.read(EXPERIMENT_TREE_PATH, max_bytes=8_000_000)
        if err or txt is None:
            return {"total_axxx": 0, "terminal_axxx": 0, "remaining_axxx": 0,
                    "predicted_at_ms": None, "eta_hours": None, "rate_per_day": None,
                    "window_days": None, "window_terminal": None,
                    "method": f"experiment tree unavailable: {err}"}
        try:
            tree = json.loads(txt)
        except Exception as exc:
            return {"total_axxx": 0, "terminal_axxx": 0, "remaining_axxx": 0,
                    "predicted_at_ms": None, "eta_hours": None, "rate_per_day": None,
                    "window_days": None, "window_terminal": None,
                    "method": f"experiment tree malformed: {exc}"}
        nodes = list((tree.get("nodes") or {}).values()) if isinstance(tree, dict) else []
        return estimate_axxx_completion(nodes, now_ms())

    def _active_project(self):
        txt, err, _ = self.json_cache.read(TASK_MD, max_bytes=100_000)
        if err or txt is None:
            out = parse_active_project("")
            out["available"] = False
            out["error"] = str(err)[:200]
            return out
        meta = parse_active_project(txt)
        whitepaper_text = ""
        if meta.get("whitepaper_path"):
            wtxt, werr, _ = self.json_cache.read(ROOT / meta["whitepaper_path"], max_bytes=4096)
            if not werr and wtxt:
                whitepaper_text = wtxt
        out = parse_active_project(txt, whitepaper_text)
        out["available"] = bool(out.get("name") or out.get("label"))
        return out

    def _checkpoint_text(self):
        txt, err, _ = self.json_cache.read(CHECKPOINT, max_bytes=500_000)
        return txt or ""

    def _git_head(self):
        m = re.search(r"\*\*Git HEAD:\*\*\s*`?([^`\s;]+)", self._checkpoint_text())
        return m.group(1).rstrip(".,") if m else None

    def _find_prereg(self, base_id, entries):
        cands = [e for e in entries if e["name"].startswith(base_id + "_") and e["name"].endswith(".md")
                 and re.search(r"preregistration", e["name"], re.I)]
        if not cands:
            cands = [e for e in entries if e["name"].startswith(base_id + "_") and e["name"].endswith(".md")
                     and not re.search(r"closeout|result", e["name"], re.I)]
        if not cands:
            return None
        cands.sort(key=lambda e: e["mtime_ms"], reverse=True)
        return cands[0]

    def _parse_json_artifact(self, name):
        p = EXPERIMENTS_DIR / name
        txt, err, _ = self.json_cache.read(p, max_bytes=300_000)
        if err or txt is None:
            return {"path": name, "error": err}
        try:
            return {"path": name, "value": json.loads(txt)}
        except Exception as exc:
            return {"path": name, "error": f"malformed JSON: {exc}"}

    def _audit_summary(self, base_id, entries):
        audits = [e for e in entries if e["name"].startswith(base_id + "_") and re.search(r"audit.*\.json$", e["name"], re.I)]
        audits.sort(key=lambda e: e["mtime_ms"], reverse=True)
        out = []
        for e in audits[:6]:
            parsed = self._parse_json_artifact(e["name"])
            vals = {}
            v = parsed.get("value")
            if isinstance(v, dict):
                for k in ("ok", "pass", "passed", "status", "stage", "verdict", "result",
                          "games_expected", "games_completed", "exit_code"):
                    if k in v and isinstance(v[k], (str, bool, int, float)):
                        vals[k] = v[k] if not isinstance(v[k], str) else v[k][:300]
                ie = v.get("integrity_errors")
                if isinstance(ie, list):
                    vals["integrity_errors_count"] = len(ie)
                    if ie:
                        vals["integrity_errors_preview"] = [
                            redact(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), 240)
                            for x in ie[:3]
                        ]
            out.append({"file": e["name"], "mtime_ms": e["mtime_ms"], "mtime": iso_from_ms(e["mtime_ms"]),
                        "summary": vals, "error": parsed.get("error")})
        return out

    def _exit_artifacts(self, arm_ids, entries):
        out = []
        by_name = {e["name"]: e for e in entries}
        for arm in arm_ids:
            name = f"{arm}_exit.json"
            e = by_name.get(name)
            if not e:
                continue
            parsed = self._parse_json_artifact(name)
            summary = {}
            v = parsed.get("value")
            if isinstance(v, dict):
                for k in ("experiment", "exit_code", "returncode", "completed_utc", "status", "stage"):
                    if k in v and isinstance(v[k], (str, bool, int, float)):
                        summary[k] = v[k] if not isinstance(v[k], str) else v[k][:300]
                if summary.get("exit_code") is None and isinstance(v.get("returncode"), int):
                    summary["exit_code"] = v["returncode"]
            item = {
                "file": name, "path": f"ai-vault-scrabble/AI_Vault/experiments/{name}",
                "mtime_ms": e["mtime_ms"], "mtime": iso_from_ms(e["mtime_ms"]), "summary": summary,
            }
            if parsed.get("error"):
                item["error"] = parsed.get("error")
            out.append(item)
        return out

    def collect(self):
        sid, sid_source = self.cfg.main_session_id()
        if not sid:
            raise RuntimeError("main session id unavailable")
        jobs, jerr = self._jobs(sid)
        if jerr:
            # Do not overwrite a previously valid active-experiment snapshot
            # with an empty one when SQLite is briefly locked/unavailable.
            raise RuntimeError(f"opencode job table unavailable: {jerr}")
        active_jobs = [j for j in jobs if str(j.get("status") or "").lower() in ACTIVE_JOB_STATUSES]
        entries, derr = self.dir_cache.entries()
        records, rec_issues = self._recent_records()
        rec_by_id = {r["id"]: r for r in records if r.get("id")}
        checkpoint = self._checkpoint_text()
        git_head = self._git_head()
        active_groups = {}
        for j in active_jobs:
            features = parse_job_command_features(j["command_full"])
            id_features = features.get("experiment_ids", {})
            base_ids = id_features.get("base_ids") or []
            script_ids = id_features.get("script_base_ids") or []
            arms = id_features.get("arms") or []
            arm_ids = id_features.get("arm_ids") or []
            if len(script_ids) == 1:
                base_id = script_ids[0]
            elif base_ids:
                base_id = max(base_ids, key=_experiment_number)
            else:
                base_id = None
            gkey = base_id or f"job:{j['id']}"
            g = active_groups.setdefault(gkey, {"base_id": base_id, "jobs": [], "arms": [], "arm_ids": arm_ids, "features": features})
            g["jobs"].append(j)
            existing_arms = {str(a).lower() for a in g["arms"]}
            for a in arms:
                if str(a).lower() not in existing_arms:
                    g["arms"].append(a)
                    existing_arms.add(str(a).lower())
            g["arm_ids"] = sorted(set(g["arm_ids"]) | set(arm_ids))
            for k, v in features.items():
                if k not in ("experiment_ids",) and k not in g["features"]:
                    g["features"][k] = v
        active = []
        for gkey, g in active_groups.items():
            base = g["base_id"]
            job_features = g["features"]
            arms = list(g["arms"])
            arm_ids = list(g["arm_ids"])
            prereg = self._find_prereg(base, entries) if base else None
            prereg_data = {}
            if prereg:
                txt, err, _ = self.json_cache.read(prereg["path"], max_bytes=500_000)
                if txt:
                    prereg_data = parse_preregistration(txt)
                prereg_data["path"] = str(Path(prereg["path"]).relative_to(ROOT)).replace("\\", "/")
                prereg_data["mtime_ms"] = prereg["mtime_ms"]
            rec = rec_by_id.get(base)
            # Discover progress files for base
            progress_files = []
            if base:
                for e in entries:
                    en_low = e["name"].lower()
                    if not e["name"].startswith(base + "_") or not en_low.endswith("_progress.jsonl"):
                        continue
                    if "smoke" in en_low or "collision_duplicate" in en_low:
                        continue
                    if arms and not any(f"_{str(a).lower()}_" in en_low for a in arms):
                        # include only main-style present arms; if no arm naming matched, allow later fallback
                        if "_main_" in en_low:
                            continue
                    progress_files.append(e)
            if not progress_files and base:
                for e in entries:
                    if e["name"].startswith(base + "_") and e["name"].endswith("_progress.jsonl") and "smoke" not in e["name"].lower():
                        progress_files.append(e)
            # Prefer the newest artifact when reruns leave multiple progress files
            # for the same arm; keep tie-breaking deterministic by filename.
            progress_files.sort(key=lambda e: (e.get("mtime_ms") or 0, e["name"]), reverse=True)
            arm_rows = []
            # map expected arms
            expected_arms = arms[:] if arms else []
            matched_names = set()
            for arm in expected_arms:
                cand = None
                arm_low = str(arm).lower()
                for e in progress_files:
                    en_low = e["name"].lower()
                    if f"_{arm_low}_" in en_low or en_low.endswith(f"_{arm_low}_progress.jsonl"):
                        cand = e
                        break
                if cand:
                    matched_names.add(cand["name"])
                    p = Path(cand["path"])
                    tr = self.trackers.setdefault(str(p), ProgressTracker())
                    if not tr.missing or p.exists():
                        tr.update(p)
                    s = tr.summary()
                    # ETA for this arm
                    intervals = [b - a for a, b in zip(s["completion_times"], s["completion_times"][1:]) if b > a]
                    exp = s.get("expected")
                    rem = max(0, (exp - s["completed"])) if isinstance(exp, int) else None
                    eta = eta_from_completion_times(intervals, rem, s["wall_times"]) if rem is not None else {
                        "available": False, "status": "indeterminate", "confidence": "indeterminate", "reason": "expected game total unknown"
                    }
                    arm_rows.append({"arm": arm, "status": "complete" if exp and s["completed"] >= exp else ("error" if s["errors"] else "running"),
                                     "file": f"docs/research/../ai-vault-scrabble/AI_Vault/experiments/{cand['name']}".replace("docs/research/../", ""),
                                     "filename": cand["name"], "mtime_ms": cand["mtime_ms"], "progress": s, "eta": eta})
                else:
                    arm_rows.append({"arm": arm, "status": "pending", "file": None, "filename": None,
                                     "progress": {"completed": 0, "started": 0, "errors": 0, "expected": job_features.get("games"), "missing": True},
                                     "eta": {"available": False, "status": "indeterminate", "confidence": "indeterminate", "reason": "progress file not created yet"}})
            # discovered progress files not matching expected arms (e.g., generic or single-arm)
            for e in progress_files:
                if e["name"] in matched_names:
                    continue
                m_arm = re.search(r"_main_([^_]+)_progress", e["name"]) or re.search(r"_([A-Za-z0-9]+)_progress", e["name"])
                arm = m_arm.group(1) if m_arm else "default"
                if any(r["arm"] == arm for r in arm_rows):
                    continue
                p = Path(e["path"])
                tr = self.trackers.setdefault(str(p), ProgressTracker())
                tr.update(p)
                s = tr.summary()
                intervals = [b - a for a, b in zip(s["completion_times"], s["completion_times"][1:]) if b > a]
                exp = s.get("expected")
                rem = max(0, (exp - s["completed"])) if isinstance(exp, int) else None
                eta = eta_from_completion_times(intervals, rem, s["wall_times"]) if rem is not None else {"available": False, "status": "indeterminate", "confidence": "indeterminate", "reason": "expected game total unknown"}
                arm_rows.append({"arm": arm, "status": "complete" if exp and s["completed"] >= exp else ("error" if s["errors"] else "running"),
                                 "file": f"ai-vault-scrabble/AI_Vault/experiments/{e['name']}", "filename": e["name"],
                                 "mtime_ms": e["mtime_ms"], "progress": s, "eta": eta})
            total_expected = sum((r["progress"].get("expected") or 0) for r in arm_rows) if arm_rows else None
            total_completed = sum(r["progress"].get("completed") or 0 for r in arm_rows)
            if total_expected == 0 and job_features.get("games") and arm_rows:
                total_expected = job_features["games"] * len(arm_rows)
            # overall ETA: use running arm throughput; apply same rate to remaining work; confidence lowered when pending arms included
            running = [r for r in arm_rows if r["status"] == "running" and (r["progress"].get("completed") or 0) > 0]
            donors = running or [r for r in arm_rows if (r["progress"].get("completed") or 0) > 0 and r["progress"].get("completion_times")]
            eta_pool = None
            if donors:
                r0 = max(donors, key=lambda r: r["progress"].get("completed") or 0)
                s0 = r0["progress"]
                intervals0 = [b - a for a, b in zip(s0["completion_times"], s0["completion_times"][1:]) if b > a]
                total_rem = (total_expected - total_completed) if total_expected else None
                pending_arms = any(r["status"] == "pending" for r in arm_rows)
                donor_complete = r0["status"] == "complete"
                eta_pool = eta_from_completion_times(intervals0, total_rem, s0["wall_times"], confidence_override="low" if (pending_arms or donor_complete) else None) if total_rem is not None else {
                    "available": False, "status": "indeterminate", "confidence": "indeterminate", "reason": "total expected workload unknown"
                }
                eta_pool["method"] = eta_pool.get("method", "") + ("; extends completed-arm throughput to pending arms (lower confidence)" if donor_complete and total_rem else ("; extends throughput to pending arms (lower confidence)" if pending_arms else ""))
            elif total_expected is not None and total_completed >= total_expected:
                eta_pool = eta_from_completion_times([], 0)
            else:
                eta_pool = {"available": False, "status": "indeterminate", "confidence": "indeterminate", "reason": "no completion timing samples yet"}
            start_ms = None
            for r in arm_rows:
                st = (r["progress"].get("panel") or {}).get("started_unix_ns")
                if st:
                    ms = int(float(st) / 1e6)
                    start_ms = ms if start_ms is None else min(start_ms, ms)
            if start_ms is None:
                start_ms = min((j["time_created"] for j in g["jobs"] if j.get("time_created")), default=None)
            # metadata assembly
            rec = rec_by_id.get(base) or {}
            title = prereg_data.get("title") or (rec.get("hypothesis") if rec else None) or (f"Active experiment {base}" if base else "Background research job")
            hypothesis = prereg_data.get("hypothesis") or rec.get("hypothesis")
            mechanism = rec.get("mechanism")
            acceptance = prereg_data.get("acceptance")
            baseline = prereg_data.get("baseline") or (rec.get("config") if rec else None)
            candidate = prereg_data.get("candidate") or (rec.get("mechanism") if rec else None)
            code_revision = rec.get("code_revision") or prereg_data.get("code_revision")
            if not code_revision and git_head:
                code_revision = f"{git_head} (from checkpoint Git HEAD; experiment freeze pending/not linked)"
            freeze = None
            for e in entries:
                if base and e["name"].startswith(base + "_") and "source_freeze" in e["name"]:
                    freeze = {"path": f"ai-vault-scrabble/AI_Vault/experiments/{e['name']}", "mtime": iso_from_ms(e["mtime_ms"])}
                    break
            audits = self._audit_summary(base, entries) if base else []
            detected_arm_ids = set(arm_ids)
            for r in arm_rows:
                panel_eid = (r.get("progress", {}).get("panel") or {}).get("experiment_id")
                if panel_eid:
                    detected_arm_ids.add(str(panel_eid))
                if base and r.get("arm"):
                    detected_arm_ids.add(f"{base}_main_{r['arm']}")
            exits = self._exit_artifacts(sorted(detected_arm_ids), entries) if base else []
            audit_failures = []
            for a in audits:
                rs = audit_failure_reasons(a)
                if rs:
                    a["failure_reasons"] = rs
                    audit_failures.append({"file": a.get("file"), "reasons": rs})
            exit_failures = []
            for x in exits:
                rs = exit_failure_reasons(x)
                if rs:
                    x["failure_reasons"] = rs
                    exit_failures.append({"file": x.get("file"), "reasons": rs})
            failures = audit_failures + exit_failures
            if failures:
                correctness_status = "verification failure detected in audit/exit artifact(s); inspect before trusting run"
            elif audits or exits:
                correctness_status = f"audit/exit artifacts detected ({len(audits)} audit(s), {len(exits)} exit(s)); post-run acceptance not inferred"
            else:
                correctness_status = "no audit artifact detected for this experiment yet"
            stages = []
            for r in arm_rows:
                stages.append(f"{r['arm']}: {r['progress'].get('completed', 0)}/{r['progress'].get('expected') or '?'} ({r['status']})")
            stage = "; ".join(stages) if stages else str(g["jobs"][0].get("status"))
            links = []
            if prereg_data.get("path"):
                links.append({"label": "Preregistration", "path": prereg_data["path"]})
            if rec.get("artifact"):
                links.append({"label": "Experiment record artifact", "path": rec.get("artifact")})
            for r in arm_rows:
                if r.get("file"):
                    links.append({"label": f"{r['arm']} progress log", "path": r["file"]})
            for j in g["jobs"]:
                links.append({"label": f"OpenCode job {j['id']} ({j['status']})", "path": None, "text": j.get("title")})
            if freeze:
                links.append({"label": "Source freeze", "path": freeze["path"]})
            if audits:
                links.append({"label": f"Smoke/audit artifacts ({len(audits)})", "path": f"ai-vault-scrabble/AI_Vault/experiments/{audits[0]['file']}", "items": audits})
            exp_obj = {
                "id": base, "group_key": gkey, "title": title, "hypothesis": hypothesis,
                "mechanism": mechanism, "phase": None, "baseline": baseline, "candidate": candidate,
                "stage": stage, "start_time_ms": start_ms, "start_time": iso_from_ms(start_ms),
                "elapsed_seconds": round((now_ms() - start_ms) / 1000.0, 1) if start_ms else None,
                "computational_budget": {k: job_features.get(k) for k in ("games", "decision_deadline_ms", "workers", "opponent_movetime_ms", "base_seed") if job_features.get(k) is not None},
                "acceptance_criteria": acceptance, "code_revision": code_revision,
                "jobs": [{"id": j["id"], "status": j["status"], "created": iso_from_ms(j["time_created"]),
                          "updated": iso_from_ms(j["time_updated"]), "kind": j["kind"], "stdout_preview": j.get("output_preview"),
                          "error_preview": j.get("error_preview"), "job_title": j.get("title")} for j in g["jobs"]],
                "arms": arm_rows,
                "progress": {
                    "completed_units": total_completed, "expected_units": total_expected,
                    "percent": round(100.0 * total_completed / total_expected, 2) if total_expected else None,
                    "unit": "games" if any("games" in "games" for _ in [0]) else "work units",
                    "indeterminate": not bool(total_expected),
                    "method": "game_complete records / panel_start.games aggregated across arms (incremental JSONL reader)",
                    "stale": any(r["progress"].get("missing") and r["status"] != "pending" for r in arm_rows),
                },
                "eta": eta_pool,
                "correctness": {"audits": audits, "exits": exits, "failures": failures,
                                "status": correctness_status,
                                "source": "audit/exit JSON files in vault experiments directory"},
                "links": links,
                "source_metadata": {"preregistration": prereg_data.get("path"), "checkpoint_excerpt": excerpt(checkpoint, 800) if checkpoint else None},
                "provenance": {
                    "jobs": "opencode.db job table read-only",
                    "preregistration": prereg_data.get("path"),
                    "progress": [r["filename"] for r in arm_rows if r.get("filename")],
                    "record": "docs/research/EXPERIMENTS.jsonl" if rec else None,
                },
            }
            active.append(exp_obj)
        active.sort(key=lambda x: x.get("start_time_ms") or 0, reverse=True)
        # checkpoint current context
        cp_text = checkpoint or ""
        cp_fields = {}
        for key, pat in {
            "last_verified": r"\*\*Last verified:\*\*\s*(.+)",
            "objective": r"\*\*Objective:\*\*\s*(.+)",
            "baseline_champion": r"\*\*Baseline champion:\*\*\s*(.+)",
            "git_head": r"\*\*Git HEAD:\*\*\s*(.+)",
            "next_action": r"\*\*(?:Next steps[^:]*|Next architecture decision|Next action[^:]*):\*\*\s*(.+)",
        }.items():
            m = re.search(pat, cp_text, re.I)
            if m:
                cp_fields[key] = excerpt(m.group(1), 1200)
        return {
            "active_experiments": active,
            "active_jobs": active_jobs,
            "recent_jobs": jobs[:8],
            "checkpoint": cp_fields,
            "between_experiments": len(active) == 0,
            "axxx_completion": self._axxx_completion(),
            "active_project": self._active_project(),
            "known_jobs_error": jerr,
            "records_issues": rec_issues,
            "collected_at": iso_from_ms(now_ms()),
            "source": "opencode.db job table + vault progress incrementally + preregistration/audit artifacts",
        }


# ---------------------------------------------------------------------------
# Supervisor operational state
# ---------------------------------------------------------------------------
class SupervisorCollector(BaseCollector):
    def __init__(self):
        super().__init__("supervisor", interval=3, stale_after_s=15)
        self.state_path = PERSISTENCE_DIR / "EXECUTION_STATE.json"
        self.log_path = PERSISTENCE_DIR / "scheduler.log"

    def collect(self):
        if not self.state_path.exists():
            raise RuntimeError("supervisor EXECUTION_STATE.json missing")
        st = json.loads(self.state_path.read_text(encoding="utf-8"))
        mtime_ms = int(self.state_path.stat().st_mtime * 1000)
        age = round((now_ms() - mtime_ms) / 1000.0, 1)
        log_mtime = int(self.log_path.stat().st_mtime * 1000) if self.log_path.exists() else None
        return {
            "state": st.get("state"), "reason": st.get("reason"), "updated_at": st.get("updated_at"),
            "updated_ms": st.get("updated_ms"), "state_file_age_seconds": age,
            "state_file": str(self.state_path.relative_to(ROOT)).replace("\\", "/"),
            "healthy": age <= 180,
            "healthy_basis": "state file updated within 180s (scheduled task every minute)",
            "session_id": st.get("session_id"),
            "active": st.get("active"), "inbox_pending": st.get("inbox_pending"),
            "goal": st.get("goal"), "jobs": st.get("jobs"),
            "checkpoint": st.get("checkpoint"), "counters": st.get("counters"),
            "last_continuation": st.get("last_continuation"),
            "recovery_history": st.get("recovery_history"),
            "last_action": st.get("last_action"), "action_result": st.get("action_result"),
            "consecutive_failures": st.get("consecutive_failures"),
            "circuit_open_until_ms": st.get("circuit_open_until_ms"),
            "control": st.get("control"), "service_recovery": st.get("service_recovery"),
            "scheduler_log_mtime": iso_from_ms(log_mtime) if log_mtime else None,
            "recent_transitions": (st.get("recovery_history") or [])[-10:],
            "provenance": {"state": str(self.state_path.relative_to(ROOT)).replace("\\", "/"), "age_seconds": age},
            "collected_at": iso_from_ms(now_ms()),
        }


# ---------------------------------------------------------------------------
# History / completed experiments / backlog
# ---------------------------------------------------------------------------
class HistoryCollector(BaseCollector):
    def __init__(self, json_cache: JsonFileCache, dir_cache: DirCache):
        super().__init__("history", interval=10, stale_after_s=45)
        self.json_cache = json_cache
        self.dir_cache = dir_cache

    def _records(self):
        txt, err, mtime = self.json_cache.read(EXPERIMENTS_JSONL, max_bytes=2_000_000)
        if err or txt is None:
            return [], [{"file": "docs/research/EXPERIMENTS.jsonl", "error": err}]
        objs, issues = parse_jsonl_objects(txt)
        recs = []
        for i, o in enumerate(objs):
            if o.get("experiment") or o.get("id") or o.get("experiment_id"):
                recs.append(extract_experiment_record(o, i))
        return recs, issues

    def _read_excerpt(self, path: Path, max_chars=4000):
        txt, err, _ = self.json_cache.read(path, max_bytes=500_000)
        if err or txt is None:
            return None
        return excerpt(txt, max_chars)

    def collect(self):
        records, issues = self._records()
        entries, derr = self.dir_cache.entries()
        closeouts = [e for e in entries if re.match(r"^M\d+.*closeout.*\.md$", e["name"], re.I)]
        closeouts.sort(key=lambda e: e["mtime_ms"], reverse=True)
        recent_closeout = closeouts[0] if closeouts else None
        closeout_data = None
        if recent_closeout:
            txt, err, _ = self.json_cache.read(recent_closeout["path"], max_bytes=500_000)
            if txt:
                closeout_data = parse_closeout_markdown(txt, f"ai-vault-scrabble/AI_Vault/experiments/{recent_closeout['name']}", recent_closeout["mtime_ms"])
                closeout_data["source"] = f"ai-vault-scrabble/AI_Vault/experiments/{recent_closeout['name']}"
                # attach prereg hypothesis for recent closeout
                cid = closeout_data.get("id")
                if cid:
                    pre = [e for e in entries if e["name"].startswith(cid + "_") and e["name"].endswith(".md") and re.search(r"preregistration", e["name"], re.I)]
                    if pre:
                        pre.sort(key=lambda e: e["mtime_ms"], reverse=True)
                        ptxt, perr, _ = self.json_cache.read(pre[0]["path"], max_bytes=500_000)
                        if ptxt:
                            pd = parse_preregistration(ptxt)
                            closeout_data["hypothesis"] = pd.get("hypothesis")
                            closeout_data["baseline"] = pd.get("baseline")
                            closeout_data["candidate"] = pd.get("candidate")
                            closeout_data["acceptance"] = pd.get("acceptance")
                            closeout_data["preregistration_path"] = f"ai-vault-scrabble/AI_Vault/experiments/{pre[0]['name']}"
        # choose latest completed: latest closeout vs latest record by experiment numeric id (or order)
        def id_num(x):
            m = re.search(r"(\d+)", str(x or ""))
            return int(m.group(1)) if m else -1
        candidates = []
        for r in records:
            candidates.append({"kind": "record", "id_num": id_num(r.get("id")), "record": r})
        if closeout_data:
            candidates.append({"kind": "closeout", "id_num": id_num(closeout_data.get("id")), "closeout": closeout_data})
        latest_completed = None
        if candidates:
            # exclude latest record if it has no outcome (pending analysis?) - still completed record if record exists
            top = max(candidates, key=lambda c: (c["id_num"], 1 if c["kind"] == "closeout" else 0))
            if top["kind"] == "closeout":
                c = top["closeout"]
                rec = next((r for r in records if r.get("id") == c.get("id")), None)
                latest_completed = {
                    "id": c.get("id"), "title": c.get("title"), "hypothesis": c.get("hypothesis") or (rec or {}).get("hypothesis"),
                    "completed_at": iso_from_ms(c.get("closeout_mtime_ms")), "completed_at_source": "closeout file mtime",
                    "outcome": c.get("outcome"), "outcome_class": c.get("outcome_class"), "tone": c.get("tone"),
                    "conclusion": c.get("conclusion"),
                    "next_action": (rec or {}).get("next_action"),
                    "metrics": (rec or {}).get("metrics") or c.get("metrics"),
                    "config": (rec or {}).get("config"), "seeds": (rec or {}).get("seeds"),
                    "primary_metric": (rec or {}).get("primary_metric"),
                    "uncertainty": (rec or {}).get("uncertainty"),
                    "analysis_status": "Recorded closeout; no strength inference" if "no strength" in str(c.get("conclusion") or "").lower() or "no inference" in str(c.get("conclusion") or "").lower() else "Recorded closeout",
                    "acceptance_status": c.get("outcome_class"),
                    "verification": {"closeout": c.get("source"), "preregistration": c.get("preregistration_path")},
                    "links": [x for x in [c.get("source"), c.get("preregistration_path")] if x],
                    "provenance": {"closeout": c.get("source"), "records": "docs/research/EXPERIMENTS.jsonl" if rec else None},
                }
            else:
                r = top["record"]
                latest_completed = {
                    "id": r.get("id"), "title": r.get("hypothesis"), "hypothesis": r.get("hypothesis"),
                    "completed_at": r.get("date"), "completed_at_source": "experiment record date",
                    "outcome": r.get("outcome"), "outcome_class": r.get("outcome_class"), "tone": r.get("tone"),
                    "conclusion": r.get("outcome"), "next_action": r.get("next_action"),
                    "metrics": r.get("metrics"), "config": r.get("config"), "seeds": r.get("seeds"),
                    "primary_metric": r.get("primary_metric"), "uncertainty": r.get("uncertainty"),
                    "analysis_status": "Recorded outcome" if r.get("outcome") else "Pending analysis",
                    "acceptance_status": r.get("outcome_class"),
                    "verification": {"artifact": r.get("artifact")},
                    "links": [r.get("artifact")] if r.get("artifact") else [],
                    "provenance": {"record": "docs/research/EXPERIMENTS.jsonl"},
                }
        # latest validated improvement (records with accepted class or adopted/validated text)
        validated = []
        for r in records:
            ot = (str(r.get("outcome") or "") + " " + str(r.get("id") or "")).lower()
            if r.get("outcome_class") == "Accepted" or "adopted" in ot and "no adoption" not in ot or "best validated" in ot:
                validated.append({"id": r.get("id"), "outcome": r.get("outcome"), "artifact": r.get("artifact"), "source": "docs/research/EXPERIMENTS.jsonl"})
        baseline = None
        cp_ex = self._read_excerpt(CHECKPOINT, 20000)
        if cp_ex:
            m = re.search(r"\*\*Baseline champion:\*\*\s*(.+)", self._read_excerpt(CHECKPOINT, 100000) or "", re.I)
            if m:
                baseline = excerpt(m.group(1), 1400)
        champion = self._read_excerpt(CHAMPION_REGISTRY, 1800)
        # history merge closeout if ID not in records
        hist = list(records)
        rec_ids = {r["id"] for r in hist}
        if closeout_data and closeout_data.get("id") and closeout_data.get("id") not in rec_ids:
            hist.append({
                "id": closeout_data.get("id"), "title": closeout_data.get("title"),
                "date": iso_from_ms(closeout_data.get("closeout_mtime_ms")),
                "hypothesis": closeout_data.get("hypothesis"), "mechanism": None,
                "config": None, "config_group": config_signature_key(None),
                "primary_metric": None, "metrics": extract_metrics({}),
                "uncertainty": None, "outcome": closeout_data.get("outcome"),
                "outcome_class": closeout_data.get("outcome_class"), "tone": closeout_data.get("tone"),
                "artifact": closeout_data.get("source"), "next_action": None,
                "source": closeout_data.get("source"), "order": 9999,
            })
        # sort chronological by numeric id if available else order
        hist_sorted = sorted(hist, key=lambda r: (id_num(r.get("id")), r.get("order") or 0))
        groups = {}
        for r in hist_sorted:
            g = r.get("config_group") or config_signature_key(None)
            groups.setdefault(g["key"], {"key": g["key"], "label": g["label"], "experiment_ids": [], "n": 0})
            groups[g["key"]]["experiment_ids"].append(r.get("id"))
            groups[g["key"]]["n"] += 1
        backlog_excerpt = self._read_excerpt(HISTORY_BACKLOG, 5000)
        hypotheses_excerpt = self._read_excerpt(RESEARCH_DIR / "HYPOTHESES.md", 1800)
        headings = []
        if backlog_excerpt:
            headings = [re.sub(r"^#+\s*", "", l).strip() for l in (self._read_excerpt(HISTORY_BACKLOG, 40000) or "").splitlines() if re.match(r"^#{2,4}\s+", l)][:20]
        return {
            "experiments": hist_sorted,
            "record_count": len(records),
            "parse_issues": issues,
            "latest_completed": latest_completed,
            "latest_validated_improvements": validated,
            "baseline_champion": baseline,
            "champion_registry_excerpt": champion,
            "config_groups": list(groups.values()),
            "backlog_excerpt": backlog_excerpt,
            "backlog_headings": headings,
            "hypotheses_excerpt": hypotheses_excerpt,
            "negative_results_excerpt": self._read_excerpt(NEGATIVE_RESULTS, 2500),
            "collected_at": iso_from_ms(now_ms()),
            "source": "docs/research/EXPERIMENTS.jsonl + vault recent closeout/prereg + checkpoint/backlog/negative docs",
        }


# ---------------------------------------------------------------------------
# Efficiency collector (main vs harness tokens etc.)
# ---------------------------------------------------------------------------
class EfficiencyCollector(BaseCollector):
    def __init__(self, cfg: ServiceConfig):
        super().__init__("efficiency", interval=12, stale_after_s=45)
        self.cfg = cfg

    def collect(self):
        if not self.cfg.db.exists():
            raise RuntimeError("opencode_db_missing")
        con = sqlite3.connect(f"file:{self.cfg.db}?mode=ro", uri=True, timeout=3)
        rows = con.execute(
            "select id,title,model,tokens_input,tokens_output,tokens_reasoning,tokens_cache_read,tokens_cache_write,time_updated,time_created from session_v2 order by time_updated desc limit 25"
        ).fetchall()
        con.close()
        sid, _ = self.cfg.main_session_id()
        harness_id = self.cfg.harness_session_id
        sessions = []
        for r in rows:
            inp, out, rea, cr, cw = r[3] or 0, r[4] or 0, r[5] or 0, r[6] or 0, r[7] or 0
            denom = inp + cr + cw
            sessions.append({
                "id": r[0], "title": r[1], "model": r[2],
                "input": inp, "output": out, "reasoning": rea, "cache_read": cr, "cache_write": cw,
                "cache_hit_pct": round(100.0 * cr / denom, 4) if denom else None,
                "time_updated": iso_from_ms(r[8]), "time_created": iso_from_ms(r[9]),
                "role": "main" if r[0] == sid else ("harness" if r[0] == harness_id else "other"),
            })
        main = next((s for s in sessions if s["id"] == sid), None)
        harness = next((s for s in sessions if s["id"] == harness_id), None) if harness_id else None
        others = [s for s in sessions if s["role"] == "other"]
        return {
            "main_session": main, "harness_session": harness,
            "harness_session_id_source": "OBSERVABILITY_HARNESS_SESSION_ID/OPENCODE_SESSION_ID env" if harness_id else None,
            "other_sessions": others[:8],
            "sessions_total": {"count": len(rows)},
            "collected_at": iso_from_ms(now_ms()),
            "source": "opencode.db session_v2 cumulative token counters + context collector",
        }


class FoundationHealthCollector(BaseCollector):
    """Read-only foundation health/identity/ROI view from docs/research/foundation."""

    def __init__(self, root=ROOT):
        super().__init__("foundation", interval=60, stale_after_s=240)
        self.root = Path(root)
        self._module = None

    def _load(self):
        if self._module is not None:
            return self._module
        p = self.root / "docs" / "research" / "foundation" / "foundation_guard.py"
        if not p.is_file():
            raise FileNotFoundError(f"foundation guard not found: {p}")
        spec = importlib.util.spec_from_file_location("_mitsake_foundation_guard_obs", str(p))
        if not spec or not spec.loader:
            raise RuntimeError("cannot load foundation guard")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self._module = mod
        return mod

    def collect(self):
        p = self.root / "docs" / "research" / "foundation" / "foundation_guard.py"
        if not p.is_file():
            return {"schema": "mitsake-foundation-health/v1", "available": False,
                    "reason": "docs/research/foundation/foundation_guard.py missing",
                    "counts": {}, "items": [], "subsystems": [], "roi": {},
                    "collected_at": iso_from_ms(now_ms())}
        mod = self._load()
        data = mod.compute_health(self.root, check_identity=True)
        data["available"] = True
        data["collected_at"] = iso_from_ms(now_ms())
        return data


class GitSyncCollector(BaseCollector):
    """Read-only view of local Git sync state written outside the repository."""

    def __init__(self, state_path=None, repo_root=None, git_runner=None):
        super().__init__("git_sync", interval=30, stale_after_s=120)
        self.state_path = Path(state_path) if state_path else self._default_state_path()
        self.repo_root = Path(repo_root) if repo_root else ROOT
        self.git_runner = git_runner

    @staticmethod
    def _default_state_path() -> Path:
        override = os.environ.get("MITSAKE_GIT_SYNC_STATE_DIR")
        if override:
            return Path(override).expanduser() / "state.json"
        local = os.environ.get("LOCALAPPDATA")
        if local:
            return Path(local) / "Mitsake" / "git_sync" / "state.json"
        return Path.home() / ".local" / "share" / "mitsake" / "git_sync" / "state.json"

    def _git(self, args):
        if self.git_runner is not None:
            try:
                return self.git_runner(args)
            except Exception:
                return 1, "", "runner failed"
        try:
            r = subprocess.run(
                ["git", "-C", str(self.repo_root), *args],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=5,
                check=False,
            )
            return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
        except Exception as exc:
            return 1, "", str(exc)

    def collect(self):
        collected = iso_from_ms(now_ms())
        if not self.state_path.is_file():
            return {"schema": "mitsake-git-sync-state/v1", "available": False,
                    "reason": "git sync state missing (scheduler has not run yet)",
                    "state_path": str(self.state_path), "collected_at": collected}
        try:
            data = json.loads(self.state_path.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError("state file is not an object")
        except Exception as exc:
            return {"schema": "mitsake-git-sync-state/v1", "available": False,
                    "reason": f"git sync state unreadable: {exc}",
                    "state_path": str(self.state_path), "collected_at": collected}
        data = dict(data)
        data["available"] = True
        data["state_path"] = str(self.state_path)
        data["collected_at"] = collected
        last_ms = data.get("last_attempt_at_ms")
        age_s = None
        overdue = True
        if isinstance(last_ms, (int, float)) and last_ms > 0:
            age_s = max(0.0, (now_ms() - last_ms) / 1000.0)
            overdue = age_s > 4500.0  # 75 min: 2.5x the 30-min interval
        data["last_attempt_age_seconds"] = round(age_s, 1) if age_s is not None else None
        data["overdue"] = overdue
        # Read-only live repo identity so rapid commits between 30-minute sync
        # windows do not make the dashboard falsely claim the old state is current.
        br_rc, br_out, _ = self._git(["rev-parse", "--abbrev-ref", "HEAD"])
        hd_rc, hd_out, _ = self._git(["rev-parse", "HEAD"])
        current_branch = br_out if br_rc == 0 and br_out else None
        current_head = hd_out if hd_rc == 0 and len(hd_out) == 40 else None
        data["current_branch"] = current_branch
        data["current_local_head"] = current_head
        head_changed = bool(current_head and data.get("local_head") and current_head != data.get("local_head"))
        branch_changed = bool(current_branch and data.get("branch") and current_branch != data.get("branch"))
        data["local_head_changed_since_sync"] = head_changed
        data["branch_changed_since_sync"] = branch_changed
        unpushed = None
        remote_head = data.get("remote_head")
        if head_changed and current_head and isinstance(remote_head, str) and len(remote_head) == 40:
            cnt_rc, cnt_out, _ = self._git(["rev-list", "--count", f"{remote_head}..{current_head}"])
            if cnt_rc == 0:
                try:
                    unpushed = int(cnt_out)
                except ValueError:
                    unpushed = None
        data["unpushed_since_last_sync"] = unpushed
        status = str(data.get("status") or "unknown")
        if not data.get("halted") and status in ("up_to_date", "pushed"):
            if head_changed:
                data["effective_status"] = "pending_next_sync"
            elif branch_changed:
                data["effective_status"] = "branch_changed_since_sync"
            else:
                data["effective_status"] = status
        else:
            data["effective_status"] = status
        return data


class DashboardService:
    def __init__(self, cfg: ServiceConfig):
        self.cfg = cfg
        self.dir_cache = DirCache(EXPERIMENTS_DIR, ttl=15.0)
        self.json_cache = JsonFileCache(ttl=5.0)
        self.collectors = {
            "runtime": RuntimeCollector(cfg),
            "context": ContextCollector(cfg),
            "allowance": AllowanceCollector(cfg),
            "processes": ProcessCollector(cfg),
            "experiments": ExperimentCollector(cfg, self.dir_cache, self.json_cache),
            "supervisor": SupervisorCollector(),
            "history": HistoryCollector(self.json_cache, self.dir_cache),
            "efficiency": EfficiencyCollector(cfg),
            "foundation": FoundationHealthCollector(ROOT),
            "git_sync": GitSyncCollector(),
        }
        self.started_at = time.time()
        self._stop = threading.Event()
        self._workers = []
        self._health_alert_state = {}
        self.last_snapshot_ms = None

    def start(self):
        if any(t.is_alive() for t in self._workers):
            return
        # initial synchronous collection so first request has data
        for c in self.collectors.values():
            c.run_collect()
        # Independent per-collector workers prevent a slow localhost API or
        # subprocess query from stalling unrelated local file/state collectors.
        self._workers = []
        for name, c in self.collectors.items():
            t = threading.Thread(target=self._collector_loop, args=(c,),
                                 name=f"dashboard-collector-{name}", daemon=True)
            self._workers.append(t)
        for t in self._workers:
            t.start()

    def stop(self):
        self._stop.set()

    def _collector_loop(self, collector):
        while not self._stop.is_set():
            if collector.due():
                collector.run_collect()
            delay = max(0.05, min(1.0, collector.next_due - time.monotonic()))
            self._stop.wait(delay)

    def collector_health(self):
        return {name: c.health() for name, c in self.collectors.items()}

    def snapshot(self):
        health = self.collector_health()
        get = lambda n: self.collectors[n].get_data()
        runtime = get("runtime") or {}
        context = get("context") or {}
        allowance = get("allowance") or {}
        procs = get("processes") or {}
        expdata = get("experiments") or {}
        sup = get("supervisor") or {}
        history = get("history") or {}
        eff = get("efficiency") or {}
        foundation = get("foundation") or {}
        git_sync = get("git_sync") if "git_sync" in self.collectors else {}
        main_sid, main_sid_source = self.cfg.main_session_id()
        # process attribution
        active = expdata.get("active_experiments") or []
        active_for_attr = []
        for e in active:
            arm_ids = []
            for a in e.get("arms") or []:
                if a.get("progress", {}).get("panel", {}).get("experiment_id"):
                    arm_ids.append(a["progress"]["panel"]["experiment_id"])
            active_for_attr.append({"base_id": e.get("id"), "id": e.get("id"), "arm_ids": arm_ids})
        raw_procs = procs.get("processes") or []
        by_pid = {p["pid"]: p for p in raw_procs}
        proc_out = {"main_research": [], "harness": [], "opencode_service": [], "uncertain": [], "other": [], "recent_ended": procs.get("recent_ended") or [], "tier2_chunks": procs.get("tier2_chunks")}
        for p in raw_procs:
            p_full = dict(p)
            p_full["command"] = p.get("command_full") or p.get("command") or ""
            a = attribution_for_process(p_full, active_for_attr, by_pid)
            out = {k: v for k, v in p.items() if k != "command_full"}
            out["attribution"] = a
            out["associated_experiment"] = a.get("experiment_id")
            out["command"] = redact(p.get("command_full") or p.get("command"), 420)
            if a["group"] == "main_job":
                proc_out["main_research"].append(out)
            elif a["group"] == "harness":
                proc_out["harness"].append(out)
            elif a["group"] == "opencode_service":
                proc_out["opencode_service"].append(out)
            elif a["group"] == "uncertain":
                proc_out["uncertain"].append(out)
            else:
                proc_out["other"].append(out)
        # attach process pids to current experiments by arm id/base match
        for e in active:
            assoc = []
            base = e.get("id") or ""
            for p in proc_out["main_research"]:
                pexp = str(p.get("associated_experiment") or "")
                if base and (pexp.lower().startswith(base.lower()) or base.lower() in (p.get("command") or "").lower()):
                    assoc.append({"pid": p.get("pid"), "name": p.get("name"), "category": p.get("category"),
                                  "cpu_percent": p.get("cpu_percent"), "memory_bytes": p.get("working_set_bytes")})
            e["processes"] = assoc
        # exit integration for recent ended/process attribution (read exit json if present)
        for p in proc_out["main_research"] + proc_out["uncertain"]:
            expid = p.get("associated_experiment")
            if expid:
                exitp = EXPERIMENTS_DIR / f"{expid}_exit.json"
                if exitp.exists():
                    try:
                        p["exit_status"] = json.loads(exitp.read_text(encoding="utf-8", errors="replace"))
                    except Exception:
                        pass
        # operational status uses supervisor state machine verbatim
        sup_state = sup.get("state") or "UNKNOWN"
        goal = sup.get("goal") or ((runtime.get("goal") or {}).get("state"))
        goal = goal or {}
        session = runtime.get("session") or {}
        title = session.get("title") or ((runtime.get("db") or {}).get("session_row") or {}).get("title")
        model = session.get("model") or ((runtime.get("db") or {}).get("session_row") or {}).get("model")
        try:
            if isinstance(model, str):
                model = json.loads(model)
        except Exception:
            pass
        active_map = runtime.get("active") or {}
        is_active = isinstance(active_map, dict) and (active_map.get(main_sid) or {}).get("type") == "running"
        recent = ((runtime.get("db") or {}).get("recent_messages") or [])
        last_assistant = next((m for m in recent if m.get("type") == "assistant"), None)
        last_user = next((m for m in recent if m.get("type") == "user"), None)
        last_synth = next((m for m in recent if m.get("type") == "synthetic"), None)
        cp = expdata.get("checkpoint") or {}
        sup_healthy = sup.get("healthy") if sup else None
        main_op = {
            "session_id": main_sid, "session_id_source": main_sid_source,
            "title": title, "model": model,
            "reasoning": (model or {}).get("variant") if isinstance(model, dict) else None,
            "active": is_active, "api": runtime.get("api"),
            "operational_state": sup_state, "state_reason": sup.get("reason"),
            "state_updated_at": sup.get("updated_at"),
            "goal_status": goal.get("status") if isinstance(goal, dict) else None,
            "goal_reason": goal.get("reason") if isinstance(goal, dict) else None,
            "goal_rounds": goal.get("rounds") if isinstance(goal, dict) else None,
            "goal_max_rounds": goal.get("maxRounds") if isinstance(goal, dict) else None,
            "goal_updated_at": iso_from_ms(goal.get("updatedAt")) if isinstance(goal, dict) and goal.get("updatedAt") else None,
            "last_activity": {"assistant": last_assistant, "user": last_user, "synthetic": last_synth},
            "last_meaningful_progress": {
                "latest_progress_file": max((r for e in active for r in ([a.get("mtime_ms") for a in e.get("arms") or [] if a.get("mtime_ms")] or [])), default=None),
                "latest_completed_experiment": (history.get("latest_completed") or {}).get("id"),
            },
            "checkpoint": cp,
            "last_checkpoint_mtime": iso_from_ms(self._file_mtime_ms(CHECKPOINT)),
            "last_compaction_count": context.get("compaction_count"),
            "last_compaction_event_time": None,
            "last_automatic_continuation": sup.get("last_continuation"),
            "last_recovery_event": ((sup.get("recovery_history") or [None])[-1] if sup.get("recovery_history") else None),
            "pending_directives": runtime.get("inbox") or {"count": None, "items": []},
            "supervisor_health": {"healthy": sup_healthy, "state_file_age_seconds": sup.get("state_file_age_seconds"),
                                  "counters": sup.get("counters"), "basis": sup.get("healthy_basis"),
                                  "consecutive_failures": sup.get("consecutive_failures"),
                                  "control": sup.get("control")},
            "session_age_seconds": round(now_s() - ((session.get("time") or {}).get("created") or (runtime.get("db") or {}).get("session_row", {}).get("time_created") or now_ms()) / 1000.0, 1) if (session.get("time") or (runtime.get("db") or {}).get("session_row")) else None,
            "current_checkpoint_summary": cp,
            "quota_waiting": sup_state == "WAITING_FOR_QUOTA_RESET",
            "provenance": {
                "operational_state": "docs/research/persistence/EXECUTION_STATE.json (supervisor authoritative)",
                "session": "OpenCode /api/session + session_v2",
                "goal": "OpenCode KV opencode.goal / supervisor state",
                "activity": "session_message recent rows",
            },
        }
        between = bool(expdata) and bool(expdata.get("between_experiments")) and len(active) == 0
        # latest completed
        latest = history.get("latest_completed")
        # alerts
        alerts = []
        for name, h in health.items():
            if not h.get("healthy"):
                alerts.append({"severity": "bad" if h.get("error") else "warn", "kind": "collector",
                               "message": f"Collector {name} degraded/stale" + (f": {h['error']}" if h.get("error") else ""),
                               "source": name})
        if sup and sup_healthy is False:
            alerts.append({"severity": "warn", "kind": "supervisor", "message": "Supervisor state file is stale (>180s)", "source": "EXECUTION_STATE.json"})
        if sup_state in ("BLOCKED_REQUIRING_USER", "STOPPED", "PAUSED_BY_USER"):
            alerts.append({"severity": "warn", "kind": "agent_state", "message": f"Supervisor state is {sup_state}: {sup.get('reason')}", "source": "EXECUTION_STATE.json"})
        if expdata.get("records_issues"):
            alerts.append({"severity": "warn", "kind": "data_quality", "message": f"EXPERIMENTS.jsonl has {len(expdata['records_issues'])} parse issue(s); valid records preserved", "source": "docs/research/EXPERIMENTS.jsonl"})
        if active:
            for e in active:
                if e.get("jobs") and not e.get("processes"):
                    alerts.append({"severity": "warn", "kind": "job_process_mismatch",
                                   "message": f"Active job for {e.get('id')} has no currently matched OS process (may be between arm stages, stale job row, or launch latency)", "source": "job table/Win32_Process"})
                if e["progress"].get("stale"):
                    alerts.append({"severity": "warn", "kind": "progress", "message": f"Progress data stale/missing for {e.get('id')}", "source": "progress files"})
                malformed = sum(int((r.get("progress") or {}).get("malformed_lines") or 0) for r in (e.get("arms") or []))
                if malformed:
                    alerts.append({"severity": "warn", "kind": "progress_parse_issue",
                                   "message": f"Progress JSONL for {e.get('id') or 'background job'} has {malformed} malformed line(s); completed counts may be understated",
                                   "source": "progress files"})
                failures = (e.get("correctness") or {}).get("failures") or []
                if failures:
                    detail = "; ".join(f"{f.get('file')}: {', '.join(f.get('reasons') or [])}" for f in failures[:3])
                    alerts.append({"severity": "bad", "kind": "experiment_integrity",
                                   "message": f"Experiment {e.get('id') or 'background job'} audit/exit failure detected: {detail}",
                                   "source": "audit/exit JSON artifacts"})
        elif between:
            alerts.append({"severity": "info", "kind": "between_experiments", "message": "No active benchmark job detected; agent may be reasoning/implementing/analyzing between experiments"})
        if runtime.get("api", {}).get("error"):
            alerts.append({"severity": "bad", "kind": "opencode_api", "message": f"OpenCode API unavailable: {runtime['api']['error']}", "source": "localhost API"})
        runtime_db_err = (runtime.get("db") or {}).get("error")
        runtime_goal_err = (runtime.get("goal") or {}).get("error")
        if runtime_db_err or runtime_goal_err:
            errs = "; ".join(x for x in (runtime_db_err, runtime_goal_err) if x)
            alerts.append({"severity": "bad", "kind": "opencode_db",
                           "message": f"OpenCode local database read failed: {errs}",
                           "source": str(self.cfg.db)})
        if foundation and foundation.get("available"):
            blockers = foundation.get("production_release_blockers") or []
            if blockers:
                alerts.append({"severity": "warn", "kind": "foundation_blockers",
                               "message": f"Foundation release blockers open: {', '.join(blockers)}",
                               "source": "docs/research/foundation/REMEDIATION_REGISTER.json"})
            drift = foundation.get("identity_drift") or {}
            if drift and not drift.get("ok"):
                alerts.append({"severity": "warn", "kind": "foundation_identity",
                               "message": f"Production identity drift: {drift.get('status')} ({', '.join(drift.get('changed_components') or [])})",
                               "source": "docs/research/foundation/PRODUCTION_IDENTITIES.json"})
            failed = [i.get("id") for i in foundation.get("items") or [] if i.get("foundation_status") == "failed"]
            if failed:
                alerts.append({"severity": "bad", "kind": "foundation_failed",
                               "message": f"Foundation verification failed for: {', '.join(failed)}",
                               "source": "docs/research/foundation/verification"})
        if git_sync:
            gs_source = str(git_sync.get("state_path") or "git sync local state")
            if not git_sync.get("available"):
                alerts.append({"severity": "warn", "kind": "git_sync_unavailable",
                               "message": f"Git sync state unavailable: {git_sync.get('reason', 'missing')}",
                               "source": gs_source})
            else:
                gs_status = str(git_sync.get("effective_status") or git_sync.get("status") or "unknown")
                gs_reason = git_sync.get("stop_reason")
                gs_error = git_sync.get("last_error")
                if git_sync.get("halted") or gs_status == "blocked":
                    alerts.append({"severity": "bad", "kind": "git_sync_blocked",
                                   "message": f"Git sync halted ({gs_reason or gs_status}): {gs_error or 'inspect git sync state'}",
                                   "source": gs_source})
                elif gs_status in ("error", "retry_exhausted") or int(git_sync.get("consecutive_failures") or 0) > 0:
                    alerts.append({"severity": "warn", "kind": "git_sync_error",
                                   "message": f"Git sync error ({gs_reason or gs_status}; failures={git_sync.get('consecutive_failures', 0)}): {gs_error or ''}",
                                   "source": gs_source})
                if git_sync.get("overdue"):
                    alerts.append({"severity": "warn", "kind": "git_sync_stale",
                                   "message": f"Git sync state overdue/stale (last attempt age {git_sync.get('last_attempt_age_seconds')}s; expected every 30 min)",
                                   "source": gs_source})
                if git_sync.get("branch_changed_since_sync"):
                    alerts.append({"severity": "warn", "kind": "git_sync_branch_changed",
                                   "message": f"Git branch changed since last sync state ({git_sync.get('branch')} -> {git_sync.get('current_branch')}); next scheduled sync will refresh state",
                                   "source": gs_source})
        snapshot = {
            "schema": "mitsake-observability-snapshot/v1",
            "generated_at": iso_from_ms(now_ms()), "generated_ms": now_ms(),
            "service": {"uptime_seconds": round(now_s() - self.started_at, 1), "host": self.cfg.host, "port": self.cfg.port,
                        "refresh_intervals": {k: v.interval for k, v in self.collectors.items()}, "read_only": True},
            "collectors": health,
            "main": main_op,
            "current_experiments": active,
            "current_experiment": active[0] if active else None,
            "between_experiments": between,
            "axxx_completion": expdata.get("axxx_completion"),
            "active_project": expdata.get("active_project"),
            "current_checkpoint": expdata.get("checkpoint") or {},
            "latest_completed": latest,
            "latest_validated_improvements": history.get("latest_validated_improvements") or [],
            "baseline_champion": history.get("baseline_champion"),
            "champion_registry_excerpt": history.get("champion_registry_excerpt"),
            "processes": proc_out,
            "process_summary": {
                "main_research": len(proc_out["main_research"]), "harness": len(proc_out["harness"]),
                "opencode_service": len(proc_out["opencode_service"]), "uncertain": len(proc_out["uncertain"]),
                "other": len(proc_out["other"]), "gpu": procs.get("gpu"),
                "collected_at": procs.get("collected_at"),
            },
            "history": {
                "experiments": history.get("experiments") or [],
                "record_count": history.get("record_count"),
                "parse_issues": history.get("parse_issues") or [],
                "config_groups": history.get("config_groups") or [],
                "backlog_excerpt": history.get("backlog_excerpt"),
                "backlog_headings": history.get("backlog_headings") or [],
                "hypotheses_excerpt": history.get("hypotheses_excerpt"),
                "negative_results_excerpt": history.get("negative_results_excerpt"),
            },
            "efficiency": {
                "context": context, "allowance": allowance, "tokens": eff,
                "compaction_history": {"count": context.get("compaction_count"), "compacted": context.get("compacted"),
                                       "note": "full event history not persisted by OpenCode local API; current counter shown"},
            },
            "foundation": foundation,
            "git_sync": git_sync,
            "alerts": alerts,
            "known_gaps": [
                "GPU utilization unavailable (no supported local telemetry configured)",
                "Per-process GPU memory not available",
                "Exact process exit codes for disappeared processes are only known when an experiment exit JSON artifact exists",
                "OpenCode compaction event timestamps are not exposed; compaction count/last state only",
                "Allowance projection requires accumulated local snapshots; shown as unavailable until >=2 timed samples",
                "Native 50-round/stall lifecycle events visible only when present in supervisor state/recovery history",
            ],
            "provenance": {
                "sources": {
                    "research_records": "docs/research/EXPERIMENTS.jsonl",
                    "checkpoint": "docs/research/SESSION_CHECKPOINT.md",
                    "vault_experiments": "ai-vault-scrabble/AI_Vault/experiments",
                    "opencode_db": str(self.cfg.db),
                    "opencode_api": "localhost read-only /api/session*, /api/experimental/* (no inference endpoints)",
                    "supervisor": "docs/research/persistence/EXECUTION_STATE.json",
                    "processes": "Windows Win32_Process (read-only CIM query)",
                    "foundation": "docs/research/foundation/{REMEDIATION_REGISTER.json,PRODUCTION_IDENTITIES.json,verification/} via foundation_guard.compute_health",
                    "git_sync": str(git_sync.get("state_path") or "out-of-repo git sync local state (dual-controlled fast-forward sync)"),
                },
                "collector_health": health,
                "derived_values": {
                    "eta": "deterministic rolling inter-completion intervals/wall_seconds; no model calls",
                    "outcome_class": "classification from recorded outcome text (original excerpt always retained)",
                    "process_attribution": "command/experiment-id match then parent ancestry; uncertain cases labeled",
                },
            },
        }
        self.last_snapshot_ms = now_ms()
        return snapshot

    def _file_mtime_ms(self, p: Path):
        try:
            return int(p.stat().st_mtime * 1000)
        except Exception:
            return None
