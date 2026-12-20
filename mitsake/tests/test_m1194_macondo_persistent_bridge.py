from __future__ import annotations

import json
import socketserver
import threading

import pytest

from scripts.m1194_macondo_persistent_bridge import request_local


class _EchoHandler(socketserver.StreamRequestHandler):
    def handle(self):
        request = json.loads(self.rfile.readline())
        self.wfile.write(json.dumps({"action": {"action": "pass"}, "echo": request}).encode() + b"\n")


def test_loopback_request_round_trips_json():
    with socketserver.TCPServer(("127.0.0.1", 0), _EchoHandler) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            response = request_local("127.0.0.1", server.server_address[1], {"rack": "AEINRST"})
        finally:
            server.shutdown()
            worker.join(timeout=2)

    assert response == {"action": {"action": "pass"}, "echo": {"rack": "AEINRST"}}


def test_loopback_request_rejects_remote_host_before_connecting():
    with pytest.raises(ValueError, match="loopback"):
        request_local("192.0.2.1", 43871, {})
