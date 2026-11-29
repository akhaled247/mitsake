"""Build and launch only the asset-free CGP helper input guard on Colab."""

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

GO_VERSION = "1.27.2"
GO_SHA256 = "ecbadb99091a3f46e31f5f934b068b1864eafa7995211b39eaddf76996045fe5"
GO_ARCHIVE = Path("/content/go1.27.2.linux-amd64.tar.gz")
M812_ARCHIVE = Path("/content/m812_source_only.zip")
M812_MANIFEST = Path("/content/m812_source_only_manifest.json")
PY_ARCHIVE = Path("/content/m814_python_source.zip")
PY_MANIFEST = Path("/content/m814_python_source_manifest.json")
ROOT = Path("/content/m814")
RESULT = Path("/content/m814_result.json")
LOG = Path("/content/m814_build.log")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def log(line: str) -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line.rstrip() + "\n")
    print(line.rstrip(), flush=True)


def run(cmd: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> str:
    log("$ " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    log(proc.stdout)
    if proc.returncode:
        raise RuntimeError(f"command exited {proc.returncode}: {' '.join(cmd[:4])}")
    return proc.stdout.strip()


def verify_archive(archive: Path, manifest_path: Path, extract_to: Path, *, python_only: bool) -> dict[str, object]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    actual_hash = sha256(archive)
    if actual_hash != manifest.get("archive_sha256"):
        raise RuntimeError(f"archive hash mismatch: {archive.name}")
    expected = {e["path"]: e for e in manifest.get("files", [])}
    with zipfile.ZipFile(archive) as zf:
        names = zf.namelist()
        if set(names) != set(expected):
            raise RuntimeError(f"archive paths differ from manifest: {archive.name}")
        for name in names:
            low = name.lower()
            parts = low.split("/")
            banned = {"data", "testdata", "fixtures", "models", "lexicons", ".git", ".tools"}
            banned_suffixes = (".kwg", ".klv2", ".gaddag", ".onnx", ".bin", ".exe", ".dll", ".pyd", ".so", ".a", ".o")
            if any(p in banned for p in parts) or low.endswith(banned_suffixes):
                raise RuntimeError(f"forbidden source/archive item: {name}")
            if python_only and not low.endswith(".py"):
                raise RuntimeError(f"non-Python input in Python source archive: {name}")
            payload = zf.read(name)
            rec = expected[name]
            if len(payload) != rec["size"] or hashlib.sha256(payload).hexdigest() != rec["sha256"]:
                raise RuntimeError(f"file hash mismatch: {name}")
        zf.extractall(extract_to)
    return {"archive_sha256": actual_hash, "file_count": len(names)}


def main() -> int:
    LOG.write_text("M814 asset-free helper startup\n", encoding="utf-8")
    result: dict[str, object] = {"experiment": "M814", "status": "running", "requested_gpu": "T4", "started_unix": time.time()}
    try:
        ROOT.mkdir(parents=True, exist_ok=True)
        ROOT.joinpath("m812").mkdir()
        ROOT.joinpath("python").mkdir()
        a = verify_archive(M812_ARCHIVE, M812_MANIFEST, ROOT / "m812", python_only=False)
        b = verify_archive(PY_ARCHIVE, PY_MANIFEST, ROOT / "python", python_only=True)
        result["archives"] = {"m812": a, "python": b}

        gpu = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
        if "T4" not in gpu:
            raise RuntimeError(f"requested T4 not present: {gpu}")
        result["gpu"] = gpu
        result["platform"] = platform.platform()
        result["python"] = sys.version

        with urllib.request.urlopen(f"https://go.dev/dl/go{GO_VERSION}.linux-amd64.tar.gz", timeout=60) as response, GO_ARCHIVE.open("wb") as output:
            deadline = time.monotonic() + 240
            while True:
                if time.monotonic() > deadline:
                    raise TimeoutError("Go toolchain download exceeded four minutes")
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
        if sha256(GO_ARCHIVE) != GO_SHA256:
            raise RuntimeError("Go toolchain archive hash mismatch")
        with tarfile.open(GO_ARCHIVE, "r:gz") as tf:
            tf.extractall("/content/m814-go", filter="data")
        go = "/content/m814-go/go/bin/go"
        env = os.environ.copy()
        env["PATH"] = f"/content/m814-go/go/bin:{env.get('PATH','')}"
        env["CGO_ENABLED"] = "0"
        result["go"] = run([go, "version"], env=env)

        work = ROOT / "m812"
        helper = work / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound"
        source = "../../../macondo-source"
        run([go, "mod", "edit", f"-replace=github.com/domino14/macondo={source}"], cwd=helper, env=env)
        module = json.loads(run([go, "list", "-m", "-json", "github.com/domino14/macondo"], cwd=helper, env=env))
        target = (work / "macondo-source").resolve()
        if Path(module.get("Replace", {}).get("Dir", "/missing")).resolve() != target:
            raise RuntimeError("Macondo dependency is not the packaged local source")
        binary = Path("/content/m814-macondo-cgp-bot")
        build_output = run([go, "build", "-p", "2", "-mod=readonly", "-o", str(binary), "."], cwd=helper, env=env)
        if "downloading github.com/domino14/macondo" in build_output.lower():
            raise RuntimeError("implicit Macondo module fetch detected")
        result["helper_sha256"] = sha256(binary)
        result["macondo_replace"] = str(target)

        sys.path.insert(0, str(ROOT / "python"))
        from scrabble_engine.macondo_client import _run_traced_helper

        trace = Path("/content/m814_helper_trace.jsonl")
        clean_env = os.environ.copy()
        for key in ("CGP_FILE", "MACONDO_DIR", "DEFAULT_LEXICON", "MACONDO_BOT_SEED"):
            clean_env.pop(key, None)
        started = time.monotonic()
        completed = _run_traced_helper([str(binary)], cwd=helper, env=clean_env, timeout=15.0, trace_path=str(trace))
        elapsed = time.monotonic() - started
        trace_row = json.loads(trace.read_text(encoding="utf-8").splitlines()[-1])
        expected_error = "CGP_FILE env or first argument required"
        valid = (
            completed.returncode != 0
            and expected_error in completed.stderr
            and trace_row["returncode"] == completed.returncode
            and trace_row["timed_out"] is False
            and trace_row["cpu_limit_fired"] is False
            and trace_row["exit_filetime_100ns"] >= trace_row["create_filetime_100ns"]
            and trace_row["kernel_cpu_seconds"] >= 0
            and trace_row["user_cpu_seconds"] >= 0
            and trace_row["stdout_sha256"] == hashlib.sha256(completed.stdout.encode()).hexdigest()
            and trace_row["stderr_sha256"] == hashlib.sha256(completed.stderr.encode()).hexdigest()
            and elapsed < 15.0
        )
        if not valid:
            raise RuntimeError(f"asset-free helper startup/trace gate failed: {completed.stderr!r} / {trace_row}")
        result["startup"] = {"pass": valid, "expected_missing_input_diagnostic": expected_error, "elapsed_seconds": elapsed, "trace": trace_row}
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
