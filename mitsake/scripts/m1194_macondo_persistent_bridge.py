"""Optional loopback worker for Macondo's one-process-per-turn custom protocol."""
from __future__ import annotations

import argparse
import hashlib
import json
import socket
import socketserver
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scripts.m1186_macondo_v1_custom_bot import _response, reconstruct_view


def _load_lexicon(name: str) -> Lexicon:
    path = default_lexicon_path()
    return Lexicon(path.read_text(encoding="utf-8").splitlines(), name=name, path=str(path))


def _decide(request: dict, lexicon: Lexicon, *, decision_cap_ms: float,
            decision_reserve_ms: float) -> dict:
    gcg = Path(request["gcg"])
    rack = request["rack"]
    view = reconstruct_view(gcg, rack, lexicon, request.get("player", "CustomBot"))
    seed_bytes = hashlib.sha256(gcg.read_bytes() + rack.encode("ascii")).digest()[:8]
    agent = SearchAgent(seed=int.from_bytes(seed_bytes, "little"),
                        candidates=int(request.get("candidates", 6)),
                        trials=int(request.get("trials", 4)),
                        total_decision_deadline_ms=decision_cap_ms,
                        search_cooperative_movegen_deadline=True,
                        search_decision_deadline_reserve_ms=decision_reserve_ms)
    move = agent.choose(view)
    return {"action": _response(move, view.board), "player": view.player,
            "board_tiles": view.board.tile_count(), "elapsed_ms": 0.0}


class _Handler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        try:
            raw = self.rfile.readline(16 * 1024 * 1024)
            request = json.loads(raw)
            started = time.perf_counter()
            response = _decide(request, self.server.lexicon,
                               decision_cap_ms=self.server.decision_cap_ms,
                               decision_reserve_ms=self.server.decision_reserve_ms)
            response["elapsed_ms"] = (time.perf_counter() - started) * 1000.0
        except Exception as exc:
            response = {"error": f"{type(exc).__name__}: {exc}"}
        trace_path = self.server.trace_path
        if trace_path is not None:
            trace_path.parent.mkdir(parents=True, exist_ok=True)
            with self.server.trace_lock:
                with trace_path.open("a", encoding="utf-8", newline="\n") as stream:
                    stream.write(json.dumps(response, separators=(",", ":")) + "\n")
        self.wfile.write(json.dumps(response, separators=(",", ":")).encode("utf-8") + b"\n")


class _Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address: tuple[str, int], lexicon: Lexicon,
                 trace_path: Path | None = None, *, decision_cap_ms: float,
                 decision_reserve_ms: float):
        self.lexicon = lexicon
        self.trace_path = trace_path
        self.trace_lock = threading.Lock()
        self.decision_cap_ms = decision_cap_ms
        self.decision_reserve_ms = decision_reserve_ms
        super().__init__(address, _Handler)


def request_local(host: str, port: int, request: dict, timeout: float = 180.0) -> dict:
    if host not in {"127.0.0.1", "::1", "localhost"}:
        raise ValueError("persistent bridge accepts loopback hosts only")
    with socket.create_connection((host, port), timeout=timeout) as connection:
        connection.settimeout(timeout)
        connection.sendall(json.dumps(request, separators=(",", ":")).encode("utf-8") + b"\n")
        stream = connection.makefile("rb")
        response = json.loads(stream.readline())
    if "error" in response:
        raise RuntimeError(response["error"])
    return response


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=43871)
    parser.add_argument("--lexicon", default="NWL23")
    parser.add_argument("--gcg", type=Path)
    parser.add_argument("--rack")
    parser.add_argument("--player", default="CustomBot")
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--server-trace", type=Path)
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--decision-cap-ms", type=float, default=2000.0)
    parser.add_argument("--decision-reserve-ms", type=float, default=20.0)
    args = parser.parse_args()
    try:
        if args.serve:
            if args.host not in {"127.0.0.1", "::1", "localhost"}:
                raise ValueError("persistent bridge accepts loopback hosts only")
            if args.decision_cap_ms <= 0 or not 0 <= args.decision_reserve_ms < args.decision_cap_ms:
                raise ValueError("invalid decision deadline/reserve")
            lexicon = _load_lexicon(args.lexicon)
            with _Server((args.host, args.port), lexicon, args.server_trace,
                         decision_cap_ms=args.decision_cap_ms,
                         decision_reserve_ms=args.decision_reserve_ms) as server:
                print(f"READY {args.host}:{args.port}", flush=True)
                server.serve_forever()
            return 0
        if args.gcg is None or args.rack is None:
            raise ValueError("client mode requires --gcg and --rack")
        result = request_local(args.host, args.port, {
            "gcg": str(args.gcg), "rack": args.rack, "player": args.player,
            "candidates": args.candidates, "trials": args.trials,
        })
        if args.trace:
            args.trace.parent.mkdir(parents=True, exist_ok=True)
            row = {key: result[key] for key in ("player", "board_tiles", "elapsed_ms", "action")}
            with args.trace.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
        print(json.dumps(result["action"], separators=(",", ":")))
        return 0
    except Exception as exc:
        print(f"Mitsake persistent bridge error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
