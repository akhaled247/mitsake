"""Reproducible Colab entry point for the preregistered M660 training job."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path("/content/M660_training_input.zip"))
    parser.add_argument("--workdir", type=Path, default=Path("/content/work"))
    # Colab launches notebooks with its own `-f <kernel.json>` arguments.
    args, _kernel_args = parser.parse_known_args()
    args.workdir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    report = {"status": "STARTED", "gpu": None, "package_install": None, "training_return_code": None}
    output_dir = args.workdir / "M-660_training_output"
    bundle = output_dir / "training_output_bundle.zip"
    try:
        with zipfile.ZipFile(args.archive) as source:
            source.extractall(args.workdir)
        import torch
        if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
            raise RuntimeError(f"requested T4 unavailable: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no CUDA'}")
        report["gpu"] = torch.cuda.get_device_name(0)
        env = os.environ.copy()
        env["PYTHONPATH"] = str(args.workdir / "mitsake") + os.pathsep + env.get("PYTHONPATH", "")
        env["OMP_NUM_THREADS"] = "1"
        env["MKL_NUM_THREADS"] = "1"
        toolchain = subprocess.run(["bash", "-lc", "command -v cargo && rustc --version"],
                                   env=env, text=True, capture_output=True, check=False)
        if toolchain.returncode != 0:
            install_rust = subprocess.run(
                ["bash", "-lc", "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal"],
                env=env, text=True, capture_output=True, check=False,
            )
            report["rustup_return_code"] = install_rust.returncode
            report["rustup_tail"] = (install_rust.stdout + install_rust.stderr)[-12000:]
            if install_rust.returncode != 0:
                raise RuntimeError("Rust toolchain installation failed")
            env["PATH"] = "/root/.cargo/bin:" + env.get("PATH", "")
            toolchain = subprocess.run(["bash", "-lc", "command -v cargo && rustc --version"],
                                       env=env, text=True, capture_output=True, check=False)
        report["rust_toolchain"] = toolchain.stdout.strip()
        if toolchain.returncode != 0:
            report["rust_toolchain_error"] = toolchain.stderr[-8000:]
            raise RuntimeError("Rust toolchain unavailable for native move generation")
        maturin_install = subprocess.run(
            [sys.executable, "-m", "pip", "install", "maturin>=1.4,<2.0"],
            cwd=args.workdir, env=env, text=True, capture_output=True, check=False,
        )
        report["maturin_install_return_code"] = maturin_install.returncode
        report["maturin_install_tail"] = (maturin_install.stdout + maturin_install.stderr)[-8000:]
        if maturin_install.returncode != 0:
            raise RuntimeError("could not install maturin")
        wheel_dir = args.workdir / "native-wheel"
        wheel_dir.mkdir(parents=True, exist_ok=True)
        build = subprocess.run(
            [sys.executable, "-m", "maturin", "build", "--release", "--manifest-path",
             str(args.workdir / "mitsake" / "scrabble_native" / "Cargo.toml"), "--out", str(wheel_dir)],
            cwd=args.workdir / "mitsake", env=env, text=True, capture_output=True, check=False,
        )
        report["native_build_return_code"] = build.returncode
        report["native_build_tail"] = (build.stdout + build.stderr)[-16000:]
        if build.returncode != 0:
            raise RuntimeError("explicit maturin native wheel build failed")
        wheels = sorted(wheel_dir.glob("*.whl"))
        if len(wheels) != 1:
            raise RuntimeError(f"expected exactly one local Mitsake wheel, found {len(wheels)}")
        install = subprocess.run(
            [sys.executable, "-m", "pip", "install", str(wheels[0])],
            cwd=args.workdir, env=env, text=True, capture_output=True, check=False,
        )
        report["package_install"] = install.returncode
        report["package_install_tail"] = (install.stdout + install.stderr)[-8000:]
        if install.returncode != 0:
            raise RuntimeError("installing explicit local Mitsake wheel failed")
        probe = subprocess.run(
            [sys.executable, "-c", "import scrabble_native; print('NATIVE_EXTENSION', scrabble_native.__file__)"],
            cwd=args.workdir, env=env, text=True, capture_output=True, check=True,
        )
        report["native_extension"] = probe.stdout.strip()
        trainer = args.workdir / "mitsake" / "scripts" / "m660_factorized_policy.py"
        experiment = args.workdir / "ai-vault-scrabble" / "AI_Vault" / "experiments"
        command = [sys.executable, str(trainer), "train",
                   "--train-turns", str(experiment / "M-658_stage0_retry1_data" / "M658-stage0-retry1.txt"),
                   "--train-games", str(experiment / "M-658_stage0_retry1_data" / "games-M658-stage0-retry1.txt"),
                   "--validation-turns", str(experiment / "M-660_validation_v2_data" / "M660-validation-v2.txt"),
                   "--validation-games", str(experiment / "M-660_validation_v2_data" / "games-M660-validation-v2.txt"),
                   "--freeze-json", str(experiment / "M-660_training_freeze_v14.json"),
                   "--output-dir", str(output_dir), "--cap-seconds", "14400"]
        run = subprocess.run(command, cwd=args.workdir, env=env, text=True,
                             capture_output=True, check=False)
        report["training_return_code"] = run.returncode
        report["training_stdout_tail"] = run.stdout[-12000:]
        report["training_stderr_tail"] = run.stderr[-12000:]
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "trainer.stdout.log").write_text(run.stdout, encoding="utf-8")
        (output_dir / "trainer.stderr.log").write_text(run.stderr, encoding="utf-8")
        report["status"] = "COMPLETE" if run.returncode == 0 else "FAILED"
        if run.returncode != 0:
            raise RuntimeError("training runner returned nonzero")
    except Exception as exc:
        report["status"] = "FAILED"
        report["error"] = f"{type(exc).__name__}: {exc}"
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "wrapper_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
            for file in sorted(output_dir.iterdir()):
                if file.is_file() and file != bundle:
                    archive.write(file, file.name)
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        print("M660_JOB_REPORT=" + json.dumps(report), flush=True)
    if report["status"] != "COMPLETE":
        raise RuntimeError(report.get("error", "M660 job failed"))


if __name__ == "__main__":
    main()
