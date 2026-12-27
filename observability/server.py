#!/usr/bin/env python3
"""Mitsake autonomous research dashboard (read-only, localhost).

Stdlib-only Python backend serving a static frontend and JSON snapshot. It
reads documented localhost OpenCode status APIs, OpenCode SQLite read-only,
supervisor telemetry, research records, and read-only Windows process metadata.
No inference endpoint is called; no write/control endpoints exist.
"""
from __future__ import annotations

import argparse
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
VERSION = "1.0.0"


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

    do_POST = do_PUT = do_DELETE = do_PATCH = lambda self: self._method_not_allowed()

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
            self._security_headers(ctype=ctype + "; charset=utf-8", no_store=False)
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
                "status": status, "version": VERSION, "read_only": True,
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
