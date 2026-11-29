"""Short diagnostic for the M811 Colab host after a remote execution timeout."""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

out = {"experiment": "M811", "phase": "host-probe", "time": time.time(), "python": sys.version, "platform": platform.platform()}
for cmd in (["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"], ["rustc", "--version"], ["cargo", "--version"], ["go", "version"], ["uv", "--version"]):
    if shutil.which(cmd[0]):
        p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
        out[cmd[0]] = {"returncode": p.returncode, "output": p.stdout.strip()}
    else:
        out[cmd[0]] = None
for label, url in (("go_download", "https://go.dev/dl/go1.27.2.linux-amd64.tar.gz"), ("rustup", "https://static.rust-lang.org/rustup/dist/x86_64-unknown-linux-gnu/rustup-init")):
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=15) as response:
            out[label] = {"status": response.status, "length": response.headers.get("Content-Length"), "url": response.geturl()}
    except Exception as exc:
        out[label] = {"error": f"{type(exc).__name__}: {exc}"}
Path("/content/m811_probe.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out, indent=2))
