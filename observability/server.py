#!/usr/bin/env python3
"""Mitsake autonomous research dashboard (read-only, localhost).

Stdlib-only Python backend serving a static frontend and JSON snapshot. It
reads documented localhost OpenCode status APIs, OpenCode SQLite read-only,
supervisor telemetry, research records, and read-only Windows process metadata.
No inference endpoint is called; no write/control endpoints exist.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import mimetypes
import os
import signal
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from collectors import DashboardService, RUNTIME_DIR, ServiceConfig, now_ms  # noqa: E402
from parsers import redact  # noqa: E402

STATIC = HERE / "static"
ALLOWED_ARTIFACT_ROOTS = [ROOT / "docs" / "research", ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"]
ALLOWED_STATIC = {"index.html", "app.js", "styles.css"}
EXPERIMENT_TREE_PATH = ROOT / "docs" / "research" / "orchestration" / "experiment_tree.json"
CONTROL_PATH = ROOT / "docs" / "research" / "persistence" / "USER_CONTROL.json"
VALID_CONTROL_ACTIONS = {
    "all_go": ("active", "dashboard control: all go"),
    "finish_current": ("finish_current", "dashboard control: stop after current background job/experiment finishes"),
    "stop_all": ("stopped", "dashboard control: stop everything"),
}
VERSION = "1.0.0"


def _utc_iso():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _atomic_write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def load_experiment_tree(path=None):
    path = Path(path or EXPERIMENT_TREE_PATH)
    tree = json.loads(path.read_text(encoding="utf-8"))
    nodes = {}
    for nid, n in (tree.get("nodes") or {}).items():
        if not isinstance(n, dict):
            continue
        nodes[nid] = {
            "id": n.get("id", nid),
            "parent": n.get("parent"),
            "kind": n.get("kind", "experiment"),
            "title": n.get("title", nid),
            "area": n.get("area", ""),
            "status": n.get("status", "unknown"),
            "tier": n.get("tier"),
            "summary": n.get("summary", ""),
            "children": n.get("children", []),
            "artifacts": n.get("artifacts", []),
            "created_at": n.get("created_at"),
            "updated_at": n.get("updated_at"),
        }
    return {
        "schema": "mitsake-experiment-tree-view/v1",
        "generated_at": _utc_iso(),
        "source": str(path),
        "tree_updated_at": tree.get("updated_at"),
        "root": tree.get("root", "ROOT"),
        "nodes": nodes,
    }


def apply_control_action(config, snap, action, control_path=None):
    """Apply a localhost-only research control action and return effects.

    Actions:
      all_go         -> USER_CONTROL active; clear a user pause/stop when needed.
      finish_current -> USER_CONTROL finish_current; wait for the current job,
                        then stop without resuming another loop.
      stop_all       -> USER_CONTROL stopped; interrupt session, cancel running
                        background jobs + pending inbox, pause active goal.
    """
    if action not in VALID_CONTROL_ACTIONS:
        raise ValueError(f"invalid control action: {action}")
    path = Path(control_path or CONTROL_PATH)
    status, reason = VALID_CONTROL_ACTIONS[action]
    previous = _read_json(path, {}) or {}
    prev_status = previous.get("status") if isinstance(previous, dict) else None
    main = (snap or {}).get("main") or {}
    sid = main.get("session_id")
    if not sid:
        try:
            sid = config.main_session_id()[0]
        except Exception:
            sid = None
    goal_status = main.get("goal_status")
    control = {"status": status, "reason": reason, "updated_at": _utc_iso()}
    _atomic_write_json(path, control)
    effects = {"session_id": sid, "goal_command": None, "interrupt": None,
               "jobs_cancelled": [], "inbox_cancelled": []}

    def api(method, endpoint, body=None, timeout=10):
        try:
            return config.api_request(method, endpoint, body, timeout=timeout)
        except Exception as exc:
            return None, f"{type(exc).__name__}: {exc}"

    if sid:
        if action == "all_go":
            # "All go" is an explicit user instruction to resume a paused goal
            # regardless of the previous USER_CONTROL status (e.g. after service
            # migration when the control file was already active).
            if goal_status == "paused":
                st, resp = api("POST", f"/api/session/{sid}/command", {"name": "goal", "text": "resume"})
                effects["goal_command"] = {"action": "resume", "status": st, "response": resp if st not in (200, 204, 205) else None}
        elif action == "finish_current":
            if goal_status == "active":
                st, resp = api("POST", f"/api/session/{sid}/command", {"name": "goal", "text": "pause"})
                effects["goal_command"] = {"action": "pause", "status": st, "response": resp if st not in (200, 204, 205) else None}
        elif action == "stop_all":
            st, resp = api("POST", f"/api/session/{sid}/interrupt?resume=false")
            effects["interrupt"] = {"status": st, "response": resp if st not in (200, 204, 205) else None}
            st, resp = api("GET", f"/api/experimental/job?sessionID={urllib.parse.quote(sid)}&status=running")
            jobs = (resp.get("data") if isinstance(resp, dict) and st == 200 else []) or []
            for job in jobs:
                jid = job.get("id") if isinstance(job, dict) else None
                if not jid:
                    continue
                cst, cresp = api("POST", f"/api/experimental/job/{urllib.parse.quote(str(jid))}/cancel?quiet=true")
                effects["jobs_cancelled"].append({"id": jid, "status": cst, "ok": cst in (200, 204, 205)})
            st, resp = api("GET", f"/api/session/{sid}/inbox")
            inbox = (resp.get("data") if isinstance(resp, dict) and st == 200 else []) or []
            for item in inbox:
                iid = item.get("id") if isinstance(item, dict) else None
                if not iid:
                    continue
                dst, _ = api("DELETE", f"/api/session/{sid}/inbox/{urllib.parse.quote(str(iid))}")
                effects["inbox_cancelled"].append({"id": iid, "status": dst, "ok": dst in (200, 204, 205)})
            if goal_status == "active":
                st, resp = api("POST", f"/api/session/{sid}/command", {"name": "goal", "text": "pause"})
                effects["goal_command"] = {"action": "pause", "status": st, "response": resp if st not in (200, 204, 205) else None}
    return {"ok": True, "action": action, "control": control, "effects": effects}


class DashboardHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, addr, handler, service, config):
        super().__init__(addr, handler)
        self.service = service
        self.config = config
        self._snap_lock = threading.Lock()
        self._snap = None
        self._snap_at = 0.0
        self.started_ms = now_ms()

    def handle_error(self, request, client_address):
        exc = sys.exc_info()[1]
        if isinstance(exc, (ConnectionResetError, ConnectionAbortedError, BrokenPipeError, TimeoutError)):
            return
        super().handle_error(request, client_address)

    def snapshot(self):
        with self._snap_lock:
            t = time.monotonic()
            if self._snap is None or t - self._snap_at >= 0.75:
                self._snap = self.service.snapshot()
                self._snap_at = t
            return self._snap


class Handler(BaseHTTPRequestHandler):
    server_version = "MitsakeDashboard/" + VERSION
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        # Avoid noisy/status-loop logging; keep only server errors quiet too.
        return

    def _security_headers(self, ctype="application/json; charset=utf-8", no_store=True):
        self.send_header("Content-Type", ctype)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        if no_store:
            self.send_header("Cache-Control", "no-store")

    def _json(self, code, obj, no_store=True):
        body = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(code)
        self._security_headers(no_store=no_store)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not getattr(self, "_head_only", False):
            self.wfile.write(body)

    def _text(self, code, text, ctype="text/plain; charset=utf-8"):
        body = text.encode("utf-8", "replace")
        self.send_response(code)
        self._security_headers(ctype=ctype, no_store=False)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not getattr(self, "_head_only", False):
            self.wfile.write(body)

    def _method_not_allowed(self):
        self._json(405, {"error": "read_only_endpoint", "message": "dashboard is read-only"})

    do_PUT = do_DELETE = do_PATCH = lambda self: self._method_not_allowed()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/api/control":
            return self._method_not_allowed()
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = -1
        if length <= 0 or length > 8192:
            return self._json(400, {"error": "invalid_body_length"})
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            return self._json(400, {"error": "invalid_json"})
        action = body.get("action") if isinstance(body, dict) else None
        if action not in VALID_CONTROL_ACTIONS:
            return self._json(400, {"error": "invalid_control_action", "actions": sorted(VALID_CONTROL_ACTIONS)})
        try:
            snap, err = self._server_snapshot()
            if err:
                return self._json(500, {"error": "snapshot_failed", "message": err})
            result = apply_control_action(self.server.config, snap, action)
            return self._json(200, result)
        except Exception as exc:
            return self._json(500, {"error": "control_failed", "message": f"{type(exc).__name__}: {exc}"})

    def do_HEAD(self):
        self._head_only = True
        try:
            self.do_GET()
        finally:
            self._head_only = False

    def _server_snapshot(self):
        try:
            return self.server.snapshot(), None
        except Exception as exc:
            return None, f"{type(exc).__name__}: {exc}"

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path == "/api/health":
            return self._health()
        if path == "/api/snapshot":
            snap, err = self._server_snapshot()
            if err:
                return self._json(500, {"error": "snapshot_failed", "message": err})
            return self._json(200, snap)
        if path == "/api/collectors":
            snap, err = self._server_snapshot()
            if err:
                return self._json(500, {"error": "snapshot_failed", "message": err})
            return self._json(200, {"generated_at": snap.get("generated_at"), "collectors": snap.get("collectors")})
        if path == "/api/experiments":
            snap, err = self._server_snapshot()
            if err:
                return self._json(500, {"error": "snapshot_failed", "message": err})
            return self._json(200, {"generated_at": snap.get("generated_at"), "experiments": (snap.get("history") or {}).get("experiments"),
                                    "parse_issues": (snap.get("history") or {}).get("parse_issues")})
        if path.startswith("/api/experiment/") and path.count("/") == 3:
            exp_id = urllib.parse.unquote(path.rsplit("/", 1)[-1])
            snap, err = self._server_snapshot()
            if err:
                return self._json(500, {"error": "snapshot_failed", "message": err})
            for e in snap.get("history", {}).get("experiments", []):
                if str(e.get("id")) == str(exp_id):
                    return self._json(200, e)
            if (snap.get("latest_completed") or {}).get("id") == exp_id:
                return self._json(200, snap.get("latest_completed"))
            return self._json(404, {"error": "experiment_not_found", "id": exp_id})
        if path == "/api/artifact":
            return self._artifact(parsed.query)
        if path == "/api/tree":
            try:
                return self._json(200, load_experiment_tree())
            except Exception as exc:
                return self._json(500, {"error": "tree_read_failed", "message": f"{type(exc).__name__}: {exc}"})
        if path == "/api/control":
            return self._json(405, {"error": "method_not_allowed", "allowed": ["POST"]})
        # static files
        rel = path.lstrip("/")
        if rel == "":
            rel = "index.html"
        if rel not in ALLOWED_STATIC:
            return self._json(404, {"error": "not_found"})
        p = STATIC / rel
        if not p.exists():
            return self._json(404, {"error": "static_file_missing"})
        try:
            body = p.read_bytes()
            ctype = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
            self.send_response(200)
            self._security_headers(ctype=ctype + "; charset=utf-8", no_store=True)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not getattr(self, "_head_only", False):
                self.wfile.write(body)
        except Exception as exc:
            return self._json(500, {"error": "static_read_failed", "message": str(exc)})

    def _health(self):
        try:
            snap = self.server.snapshot()
            health = snap.get("collectors") or {}
            bad = [k for k, v in health.items() if not v.get("healthy")]
            status = "ok" if not bad else "degraded"
            return self._json(200, {
                "status": status, "version": VERSION, "read_only": False,
                "control_actions": sorted(VALID_CONTROL_ACTIONS),
                "uptime_seconds": round((now_ms() - self.server.started_ms) / 1000.0, 1),
                "generated_at": snap.get("generated_at"),
                "snapshot_age_seconds": round((now_ms() - (snap.get("generated_ms") or now_ms())) / 1000.0, 2),
                "unhealthy_collectors": bad, "collector_health": health,
            })
        except Exception as exc:
            return self._json(503, {"status": "error", "error": f"{type(exc).__name__}: {exc}"})

    def _artifact(self, query):
        q = urllib.parse.parse_qs(query)
        rel = (q.get("path") or [""])[0].replace("\\", "/").strip()
        if not rel:
            return self._json(400, {"error": "path_required"})
        try:
            target = (ROOT / rel).resolve()
        except Exception:
            return self._json(400, {"error": "invalid_path"})
        allowed = False
        for root in ALLOWED_ARTIFACT_ROOTS:
            try:
                target.relative_to(root.resolve())
                allowed = True
                break
            except Exception:
                pass
        if not allowed:
            return self._json(403, {"error": "path_not_allowed", "message": "only research docs and vault experiment artifacts are readable"})
        if not target.is_file():
            return self._json(404, {"error": "artifact_not_found", "path": rel})
        try:
            size = target.stat().st_size
            max_bytes = 65536
            with target.open("rb") as f:
                data = f.read(max_bytes + 1)
            truncated = len(data) > max_bytes
            text = data[:max_bytes].decode("utf-8", "replace")
            text = redact(text, 60000, collapse=False)
            return self._json(200, {"path": rel, "size_bytes": size, "truncated": truncated, "content": text})
        except Exception as exc:
            return self._json(500, {"error": "artifact_read_failed", "message": f"{type(exc).__name__}: {exc}"})


def main():
    ap = argparse.ArgumentParser(description="Mitsake read-only local research dashboard")
    ap.add_argument("--host", default=os.environ.get("OBSERVABILITY_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("OBSERVABILITY_PORT", "8787")))
    ap.add_argument("--pid-file", default=str(RUNTIME_DIR / "server.pid"))
    args = ap.parse_args()
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Refusing non-loopback bind without explicit separate authorization/configuration")
    cfg = ServiceConfig()
    cfg.host, cfg.port = args.host, args.port
    service = DashboardService(cfg)
    service.start()
    server = DashboardHTTPServer((args.host, args.port), Handler, service, cfg)
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    pid_path = Path(args.pid_file)
    pid_path.write_text(str(os.getpid()), encoding="utf-8")

    def _stop(signum=None, frame=None):
        threading.Thread(target=server.shutdown, daemon=True).start()

    try:
        signal.signal(signal.SIGINT, _stop)
        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, _stop)
    except Exception:
        pass
    print(f"Mitsake dashboard listening on http://{args.host}:{args.port} (read-only)", flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    finally:
        service.stop()
        server.server_close()
        try:
            if pid_path.exists() and pid_path.read_text().strip() == str(os.getpid()):
                pid_path.unlink()
        except Exception:
            pass


if __name__ == "__main__":
    main()
