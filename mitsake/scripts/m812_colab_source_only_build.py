"""Build the M812 helper against only the verified local Macondo Go source."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile
from pathlib import Path

ARCHIVE = Path("/content/m812_source_only.zip")
MANIFEST = Path("/content/m812_source_only_manifest.json")
RESULT = Path("/content/m812_result.json")
LOG = Path("/content/m812_build.log")
ROOT = Path("/content/m812")
GO_VERSION = "1.27.2"
GO_SHA256 = "ecbadb99091a3f46e31f5f934b068b1864eafa7995211b39eaddf76996045fe5"
FORBIDDEN_SUFFIXES = (".kwg", ".klv2", ".gaddag", ".onnx", ".bin", ".exe", ".dll", ".pyd", ".so", ".a", ".o", ".test")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def log(line: str) -> None:
    with LOG.open("a", encoding="utf-8") as stream:
        stream.write(line.rstrip() + "\n")
    print(line.rstrip(), flush=True)


def run(command: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> str:
    log("$ " + " ".join(command))
    proc = subprocess.run(command, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    log(proc.stdout)
    if proc.returncode:
        raise RuntimeError(f"command exited {proc.returncode}: {' '.join(command[:3])}")
    return proc.stdout.strip()


def main() -> int:
    LOG.write_text("M812 source-only helper build\n", encoding="utf-8")
    result: dict[str, object] = {"experiment": "M812", "status": "running", "gpu_requested": "T4", "started_unix": time.time()}
    try:
        if not ARCHIVE.is_file() or not MANIFEST.is_file():
            raise RuntimeError("archive or source manifest missing")
        meta = json.loads(MANIFEST.read_text(encoding="utf-8"))
        archive_hash = sha256(ARCHIVE)
        if archive_hash != meta.get("archive_sha256"):
            raise RuntimeError("archive hash mismatch")
        ROOT.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ARCHIVE) as zf:
            names = zf.namelist()
            records = {entry["path"]: entry for entry in meta.get("files", [])}
            if set(names) != set(records):
                raise RuntimeError("archive members differ from manifest")
            bad = [n for n in names if any(p in {"data", "testdata", "fixtures", "models", "lexicons"} for p in n.lower().split("/")) or n.lower().endswith(FORBIDDEN_SUFFIXES)]
            if bad:
                raise RuntimeError(f"forbidden paths or binary assets in archive: {bad[:10]}")
            for name in names:
                payload = zf.read(name)
                rec = records[name]
                if len(payload) != rec["size"] or hashlib.sha256(payload).hexdigest() != rec["sha256"]:
                    raise RuntimeError(f"file hash mismatch: {name}")
            zf.extractall(ROOT)
        log(f"Verified {len(names)} allowlisted files; archive SHA-256 {archive_hash}")
        gpu = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
        if "T4" not in gpu:
            raise RuntimeError(f"requested T4 not present: {gpu}")
        result["gpu"] = gpu
        result["platform"] = platform.platform()
        result["cpu_affinity"] = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
        go_tar = Path("/content/go1.27.2.linux-amd64.tar.gz")
        with urllib.request.urlopen("https://go.dev/dl/go1.27.2.linux-amd64.tar.gz", timeout=60) as response, go_tar.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
        if sha256(go_tar) != GO_SHA256:
            raise RuntimeError("Go toolchain archive SHA-256 mismatch")
        with tarfile.open(go_tar, "r:gz") as tf:
            tf.extractall("/content/m812-go", filter="data")
        go = "/content/m812-go/go/bin/go"
        env = os.environ.copy()
        env["PATH"] = f"/content/m812-go/go/bin:{env.get('PATH', '')}"
        env["CGO_ENABLED"] = "0"
        result["go"] = run([go, "version"], env=env)

        helper = ROOT / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound"
        local_source = "../../../macondo-source"
        run([go, "mod", "edit", f"-replace=github.com/domino14/macondo={local_source}"], cwd=helper, env=env)
        module_json = run([go, "list", "-m", "-json", "github.com/domino14/macondo"], cwd=helper, env=env)
        module_info = json.loads(module_json)
        replacement = module_info.get("Replace", {})
        if not replacement.get("Dir") or Path(replacement["Dir"]).resolve() != (ROOT / "macondo-source").resolve():
            raise RuntimeError(f"Macondo module did not resolve to packaged local source: {module_info}")
        result["macondo_module_resolution"] = {"version": module_info.get("Version"), "replace_dir": replacement.get("Dir"), "network_module_fetch": False}
        exe = Path("/content/m812-macondo-cgp-bot")
        build_log = run([go, "build", "-p", "2", "-mod=readonly", "-o", str(exe), "."], cwd=helper, env=env)
        if "downloading github.com/domino14/macondo" in build_log.lower():
            raise RuntimeError("Go attempted an implicit Macondo module download")
        result["helper_build"] = "passed; Macondo source resolved locally; helper not invoked"
        result["helper_sha256"] = sha256(exe)
        result["archive_sha256"] = archive_hash
        result["file_count"] = len(names)
        result["status"] = "pass"
    except Exception as exc:
        result["status"] = "fail"
        result["error"] = f"{type(exc).__name__}: {exc}"
        log(result["error"])
    result["finished_unix"] = time.time()
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
