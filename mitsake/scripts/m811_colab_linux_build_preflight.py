"""Bounded Linux build/import/CLI preflight for M811; no game or lexicon use."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path("/content/m811")
ARCHIVE = Path("/content/m811_source.zip")
MANIFEST = Path("/content/m811_source_manifest.json")
RESULT = Path("/content/m811_result.json")
LOG = Path("/content/m811_build.log")
GO_VERSION = "1.27.2"
GO_ARCHIVE_SHA256 = "ecbadb99091a3f46e31f5f934b068b1864eafa7995211b39eaddf76996045fe5"
RUST_VERSION = "1.99.0"
MATUREN_VERSION = "1.15.0"


class Logger:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def add(self, text: str) -> None:
        self.lines.append(text.rstrip())
        with LOG.open("a", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")
        print(text.rstrip(), flush=True)


def run(cmd: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None, logger: Logger) -> str:
    logger.add("$ " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    logger.add(proc.stdout)
    if proc.returncode:
        raise RuntimeError(f"command exited {proc.returncode}: {cmd[0]}")
    return proc.stdout.strip()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def bounded_download(url: str, target: Path, *, max_seconds: int = 240) -> None:
    deadline = time.monotonic() + max_seconds
    with urllib.request.urlopen(url, timeout=60) as response, target.open("wb") as dest:
        while True:
            if time.monotonic() > deadline:
                raise TimeoutError(f"download exceeded {max_seconds}s: {url}")
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            dest.write(chunk)


def main() -> int:
    started = time.time()
    logger = Logger()
    LOG.write_text("M811 bounded Linux build preflight\n", encoding="utf-8")
    result: dict[str, object] = {"experiment": "M811", "status": "running", "started_unix": started, "requested_gpu": "T4"}
    try:
        if not ARCHIVE.is_file() or not MANIFEST.is_file():
            raise RuntimeError("source archive or allowlist manifest input is missing")
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        actual_archive_sha = sha256(ARCHIVE)
        if actual_archive_sha != manifest.get("archive_sha256"):
            raise RuntimeError("archive SHA-256 does not match local prerelease manifest")
        ROOT.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ARCHIVE) as zf:
            names = zf.namelist()
            forbidden = [n for n in names if any(x in n.lower().split("/") for x in ("lexicons", ".tools", ".git", "data", "datasets", "fixtures")) or n.lower().endswith((".kwg", ".klv2", ".exe", ".dll", ".pyd", ".so", ".dylib", ".sqlite", ".db"))]
            if forbidden:
                raise RuntimeError(f"archive violates source-only allowlist: {forbidden[:8]}")
            expected = {entry["path"]: entry for entry in manifest.get("files", [])}
            if set(names) != set(expected):
                raise RuntimeError("archive member paths differ from manifest allowlist")
            for name in names:
                payload = zf.read(name)
                entry = expected[name]
                if len(payload) != entry["size"] or hashlib.sha256(payload).hexdigest() != entry["sha256"]:
                    raise RuntimeError(f"source integrity mismatch for {name}")
            zf.extractall(ROOT)
        result["archive_sha256"] = actual_archive_sha
        result["archive_member_count"] = len(names)
        result["forbidden_paths_found"] = 0

        gpu = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"], logger=logger)
        if "T4" not in gpu:
            raise RuntimeError(f"requested T4 not present: {gpu}")
        result["gpu"] = gpu
        result["platform"] = platform.platform()
        result["processor"] = platform.processor()
        try:
            result["cpu_affinity"] = sorted(os.sched_getaffinity(0))
        except Exception:
            result["cpu_affinity"] = None
        result["host_python"] = sys.version

        go_tar = Path("/content/go.tar.gz")
        go_url = f"https://go.dev/dl/go{GO_VERSION}.linux-amd64.tar.gz"
        logger.add("Downloading pinned Go toolchain (bounded transfer).")
        bounded_download(go_url, go_tar)
        actual_go_sha = sha256(go_tar)
        if actual_go_sha != GO_ARCHIVE_SHA256:
            raise RuntimeError(f"Go archive checksum mismatch: {actual_go_sha}")
        with tarfile.open(go_tar, "r:gz") as tf:
            tf.extractall("/content/go-install", filter="data")
        go_bin = "/content/go-install/go/bin/go"
        env = os.environ.copy()
        env["PATH"] = f"/content/go-install/go/bin:/root/.cargo/bin:{env.get('PATH', '')}"
        env["CGO_ENABLED"] = "0"
        result["go"] = run([go_bin, "version"], logger=logger, env=env)
        if f"go{GO_VERSION}" not in str(result["go"]):
            raise RuntimeError("Go toolchain version mismatch")

        if sys.version_info[:2] != (3, 13):
            raise RuntimeError(f"registered runtime requires Python 3.13, got {sys.version.split()[0]}")
        py = sys.executable
        result["python"] = run([py, "--version"], logger=logger, env=env)
        if "Python 3.13." not in str(result["python"]):
            raise RuntimeError("Python 3.13 interpreter unavailable")
        uv = shutil.which("uv")
        if not uv:
            raise RuntimeError("uv is absent from the Colab image; unpinned bootstrap prohibited")
        run([uv, "pip", "install", "--python", py, f"maturin=={MATUREN_VERSION}"], logger=logger, env=env)
        rustup = shutil.which("rustup")
        if not rustup:
            installer = Path("/content/rustup-init")
            logger.add("Downloading official rustup installer (bounded transfer).")
            bounded_download("https://static.rust-lang.org/rustup/dist/x86_64-unknown-linux-gnu/rustup-init", installer)
            installer.chmod(0o755)
            run([str(installer), "-y", "--profile", "minimal", "--default-toolchain", RUST_VERSION, "--no-modify-path"], logger=logger, env=env)
            rustup = "/root/.cargo/bin/rustup"
        installed = run([rustup, "toolchain", "list"], logger=logger, env=env)
        if not any(line.startswith(RUST_VERSION) for line in installed.splitlines()):
            run([rustup, "toolchain", "install", RUST_VERSION, "--profile", "minimal"], logger=logger, env=env)
        env["RUSTUP_TOOLCHAIN"] = RUST_VERSION
        env["PATH"] = f"/root/.cargo/bin:{env['PATH']}"
        result["rustc"] = run(["rustc", "--version"], logger=logger, env=env)
        result["cargo"] = run(["cargo", "--version"], logger=logger, env=env)
        if RUST_VERSION not in str(result["rustc"]):
            raise RuntimeError("Rust toolchain version mismatch")

        project = ROOT / "mitsake"
        maturin = shutil.which("maturin")
        if not maturin:
            maturin = str(Path(sys.executable).parent / "maturin")
        run([maturin, "build", "--release", "--interpreter", py, "--out", "/content/m811-wheels"], cwd=project, env=env, logger=logger)
        wheels = list(Path("/content/m811-wheels").glob("*.whl"))
        if len(wheels) != 1:
            raise RuntimeError(f"expected one native wheel, found {len(wheels)}")
        run([uv, "pip", "install", "--python", py, str(wheels[0])], logger=logger, env=env)
        result["native_import"] = run([py, "-c", "import scrabble_native; print('scrabble_native import OK')"], cwd=project, env=env, logger=logger)
        help_out = run([py, "scripts/ex043_macondo_panel.py", "--help"], cwd=project, env=env, logger=logger)
        if "--search-bagless-horizon-endgame" not in help_out:
            raise RuntimeError("EX-043 help does not expose the registered M810 flag")
        result["ex043_help"] = "passed; bagless-horizon flag present"

        helper = ROOT / "mitsake" / "cmd" / "macondo-cgp-bot-v0.13.9-context-bound"
        gm = helper / "go.mod"
        run([go_bin, "mod", "edit", "-dropreplace=github.com/domino14/macondo"], cwd=helper, env=env, logger=logger)
        # Compile against the checksum-pinned public v0.13.9 module; no Macondo assets are fetched or executed.
        helper_bin = Path("/content/m811-macondo-cgp-bot")
        run([go_bin, "build", "-p", "2", "-mod=readonly", "-o", str(helper_bin), "."], cwd=helper, env=env, logger=logger)
        result["helper_build"] = "passed against github.com/domino14/macondo v0.13.9; helper not invoked"
        result["go_sum_sha256"] = sha256(helper / "go.sum")
        result["status"] = "pass"
    except Exception as exc:
        result["status"] = "fail"
        result["error"] = f"{type(exc).__name__}: {exc}"
        logger.add(result["error"])
    result["finished_unix"] = time.time()
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
