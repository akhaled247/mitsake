"""Run M699 exact-parity tests and verify the loaded native/runtime artifacts."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
import scrabble_native.scrabble_native as native  # noqa: E402


def main():
    start = time.monotonic()
    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_m675_information_set.py",
         "tests/test_m681_root_policy.py", "tests/test_m698_search_audit.py",
         "tests/test_m699_belief_dag.py", "-q"],
        cwd=ENGINE, capture_output=True, text=True, timeout=180,
    )
    if tests.returncode:
        raise SystemExit(f"M699 focused tests failed:\n{tests.stdout}\n{tests.stderr}")
    paths = [
        ENGINE / "scrabble_engine/m699_belief_dag.py",
        ENGINE / "scripts/m699_collect_public.py",
        ENGINE / "scripts/m699_freeze_cohort.py",
        ENGINE / "scripts/m699_solver_worker.py",
        ENGINE / "scripts/m699_run.py",
    ]
    compile_result = subprocess.run(
        [sys.executable, "-m", "py_compile", *[str(path) for path in paths]],
        cwd=ENGINE, capture_output=True, text=True, timeout=60,
    )
    if compile_result.returncode:
        raise SystemExit(f"M699 source compilation failed:\n{compile_result.stderr}")
    extension = Path(native.__file__).resolve()
    result = {
        "experiment": "M699", "tier1": "PASS",
        "focused_pytest_return_code": tests.returncode,
        "focused_pytest_output": tests.stdout.strip(),
        "compile_return_code": compile_result.returncode,
        "python_executable": sys.executable, "python_version": sys.version,
        "platform": platform.platform(),
        "native_extension_path": str(extension),
        "native_extension_sha256": hashlib.sha256(extension.read_bytes()).hexdigest(),
        "elapsed_seconds": time.monotonic() - start,
        "source_seeds_used": False,
    }
    out = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-699_tier1_results.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M699 Tier 1 results: {out}")
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
