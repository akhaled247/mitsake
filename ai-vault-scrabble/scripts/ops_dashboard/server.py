"""Live ops dashboard: stdlib HTTP server + SSE file polling.

Usage (from repo root):
  python ai-vault-scrabble/scripts/ops_dashboard/server.py

Optional env:
  OPS_DASHBOARD_PORT=8766
  OPS_DASHBOARD_TERMINALS=C:\\Users\\...\\.cursor\\projects\\...\\terminals
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

SCRIPT_DIR = Path(__file__).resolve().parent
STATIC_DIR = SCRIPT_DIR / "static"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from state import REPO_ROOT, build_state, state_to_json  # noqa: E402

DEFAULT_TERMINALS = Path(
    os.environ.get(
        "OPS_DASHBOARD_TERMINALS",
        Path.home() / ".cursor" / "projects" / "C-GitHub-scrabble" / "terminals",
    )
)

WATCH_PATHS = [
    REPO_ROOT / "tasks" / "todo.md",
    REPO_ROOT / "tasks" / "plan.md",
    REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "AGENT_CURRENT.md",
    REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "ops" / "status.json",
    REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints",
    REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "bench-external",
    REPO_ROOT / "docs" / "spec" / "SPEC-mitsake-ladder-supremacy.md",
    SCRIPT_DIR / "blog" / "manifest.json",
]


class StateCache:
    def __init__(self, terminals_dir: Path | None) -> None:
        self.terminals_dir = terminals_dir
        self._lock = threading.Lock()
        self._json: str = ""
        self._etag: str = ""

    def refresh(self) -> tuple[str, str]:
        state = build_state(self.terminals_dir)
        payload = state_to_json(state)
        text = json.dumps(payload, separators=(",", ":"))
        etag = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        with self._lock:
            self._json = text
            self._etag = etag
        return text, etag

    def get(self) -> tuple[str, str]:
        with self._lock:
            if not self._json:
                return self.refresh()
            return self._json, self._etag


CACHE = StateCache(DEFAULT_TERMINALS if DEFAULT_TERMINALS.is_dir() else None)


def _safe_repo_path(rel: str) -> Path | None:
    rel = rel.replace("\\", "/").lstrip("/")
    if ".." in rel.split("/"):
        return None
    full = (REPO_ROOT / rel).resolve()
    try:
        full.relative_to(REPO_ROOT.resolve())
    except ValueError:
        return None
    return full


class Handler(BaseHTTPRequestHandler):
    server_version = "ScrabbleOpsDashboard/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        if os.environ.get("OPS_DASHBOARD_QUIET"):
            return
        super().log_message(fmt, *args)

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")

    def _send_json(self, code: int, obj: Any, etag: str | None = None) -> None:
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if etag:
            self.send_header("ETag", etag)
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(
        self, code: int, body: bytes, content_type: str, extra_headers: dict[str, str] | None = None
    ) -> None:
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._serve_static("index.html", "text/html; charset=utf-8")
            return
        if path.startswith("/static/"):
            name = path[len("/static/") :]
            if re.fullmatch(r"[a-zA-Z0-9_.-]+", name):
                ext = name.rsplit(".", 1)[-1]
                ctype = {
                    "css": "text/css; charset=utf-8",
                    "js": "application/javascript; charset=utf-8",
                }.get(ext, "application/octet-stream")
                self._serve_static(name, ctype)
            else:
                self.send_error(HTTPStatus.NOT_FOUND)
            return
        if path == "/api/state":
            text, etag = CACHE.get()
            inm = self.headers.get("If-None-Match")
            if inm and inm.strip('"') == etag:
                self.send_response(HTTPStatus.NOT_MODIFIED)
                self._cors()
                self.end_headers()
                return
            self._send_bytes(
                HTTPStatus.OK,
                text.encode("utf-8"),
                "application/json; charset=utf-8",
                {"ETag": f'"{etag}"'},
            )
            return
        if path == "/api/events":
            self._sse_stream()
            return
        if path == "/api/file":
            qs = parse_qs(parsed.query)
            rel = qs.get("path", [""])[0]
            full = _safe_repo_path(unquote(rel))
            if not full or not full.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            try:
                data = full.read_bytes()
            except OSError:
                self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR)
                return
            ctype = "text/plain; charset=utf-8"
            if full.suffix == ".md":
                ctype = "text/markdown; charset=utf-8"
            elif full.suffix == ".html":
                ctype = "text/html; charset=utf-8"
            elif full.suffix == ".json":
                ctype = "application/json; charset=utf-8"
            self._send_bytes(HTTPStatus.OK, data, ctype)
            return
        if path == "/api/catalog":
            full = REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "diagnostics" / "cap_hit_runs_catalog.html"
            if not full.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            self._send_bytes(HTTPStatus.OK, full.read_bytes(), "text/html; charset=utf-8")
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def _serve_static(self, name: str, content_type: str) -> None:
        fp = STATIC_DIR / name
        if not fp.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        self._send_bytes(HTTPStatus.OK, fp.read_bytes(), content_type)

    def _sse_stream(self) -> None:
        self.send_response(HTTPStatus.OK)
        self._cors()
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        last_etag = ""
        try:
            for _ in range(3600):
                text, etag = CACHE.refresh()
                if etag != last_etag:
                    self.wfile.write(f"event: state\ndata: {text}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    last_etag = etag
                else:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                time.sleep(2)
        except (BrokenPipeError, ConnectionResetError):
            return


def _poll_loop(interval: float) -> None:
    while True:
        CACHE.refresh()
        time.sleep(interval)


def main() -> int:
    parser = argparse.ArgumentParser(description="Scrabble NWL23 live ops dashboard")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("OPS_DASHBOARD_PORT", "8766")),
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--terminals", type=Path, default=DEFAULT_TERMINALS)
    args = parser.parse_args()

    global CACHE
    td = args.terminals if args.terminals.is_dir() else None
    CACHE = StateCache(td)

    CACHE.refresh()
    threading.Thread(target=_poll_loop, args=(2.0,), daemon=True).start()

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Ops dashboard: http://{args.host}:{args.port}/  (repo: {REPO_ROOT})")
    print("  Toolbar: Ladder roadmap | Blog | Cap-hit catalog")
    if not td:
        print("Note: terminals folder not found; set OPS_DASHBOARD_TERMINALS for live CLI view.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
