#!/usr/bin/env python3
"""One-call targeted verification wrapper with a compact pass/fail summary.

Avoids multiple model turns for syntax checks, targeted pytest runs, and
commit-policy checks. Never prints full logs unless a check fails (bounded tail).

Examples:
  harness_check.py --py docs/research/tools/experiment_lifecycle.py \
      --js observability/static/app.js \
      --pytest docs/research/tools/tests/test_experiment_lifecycle.py
  harness_check.py --policy-message "fix(observability): example"
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[2]


def _tail(text: str, limit: int = 800) -> str:
    text = "\n".join(line.rstrip() for line in text.strip().splitlines() if line.strip())
    if len(text) <= limit:
        return text
    return text[-limit:]


def check_python_syntax(path: Path) -> dict[str, Any]:
    target = path.resolve()
    if not target.is_file():
        return {"kind": "py", "target": str(path), "ok": False, "status": "fail",
                "summary": "file not found"}
    try:
        source = target.read_text(encoding="utf-8")
        compile(source, str(target), "exec")
        return {"kind": "py", "target": str(path), "ok": True, "status": "pass",
                "summary": "syntax ok"}
    except Exception as exc:
        return {"kind": "py", "target": str(path), "ok": False, "status": "fail",
                "summary": f"{type(exc).__name__}: {exc}"}


def check_js_syntax(path: Path, timeout: float) -> dict[str, Any]:
    node = shutil.which("node")
    if not node:
        return {"kind": "js", "target": str(path), "ok": True, "status": "skip",
                "summary": "node unavailable; skipped"}
    if not path.is_file():
        return {"kind": "js", "target": str(path), "ok": False, "status": "fail",
                "summary": "file not found"}
    proc = subprocess.run([node, "--check", str(path)], capture_output=True, text=True, timeout=timeout)
    ok = proc.returncode == 0
    return {"kind": "js", "target": str(path), "ok": ok, "status": "pass" if ok else "fail",
            "summary": "syntax ok" if ok else _tail((proc.stdout or "") + (proc.stderr or ""), 500)}


def check_pytest(paths: list[str], timeout: float, extra_args: list[str]) -> dict[str, Any]:
    if not paths:
        return {"kind": "pytest", "target": [], "ok": True, "status": "skip", "summary": "no targets"}
    cmd = [sys.executable, "-m", "pytest", *paths, "-q", *extra_args]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"kind": "pytest", "target": paths, "ok": False, "status": "timeout",
                "summary": f"pytest exceeded {timeout:.0f}s"}
    output = (proc.stdout or "") + (proc.stderr or "")
    lines = [ln.strip() for ln in output.splitlines() if ln.strip()]
    summary = " | ".join(lines[-2:])[:400] if lines else f"exit {proc.returncode}"
    ok = proc.returncode == 0
    return {"kind": "pytest", "target": paths, "ok": ok, "status": "pass" if ok else "fail",
            "summary": summary, "tail": None if ok else _tail(output, 1200)}


def _run_policy(root: Path, args: list[str], timeout: float) -> dict[str, Any]:
    script = HERE / "version_control_policy.py"
    cmd = [sys.executable, str(script), *args]
    if args and args[0] == "validate-staged":
        cmd += ["--repo", str(root)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    output = (proc.stdout or "") + (proc.stderr or "")
    ok = proc.returncode == 0
    return {"kind": "policy", "target": " ".join(args), "ok": ok,
            "status": "pass" if ok else "fail",
            "summary": _tail(output, 300) or ("ok" if ok else f"exit {proc.returncode}")}


def run_checks(root: Path, args: argparse.Namespace) -> dict[str, Any]:
    root = root.resolve()
    checks: list[dict[str, Any]] = []
    for rel in args.py or []:
        checks.append(check_python_syntax(root / rel if not Path(rel).is_absolute() else Path(rel)))
    for rel in args.js or []:
        checks.append(check_js_syntax(root / rel if not Path(rel).is_absolute() else Path(rel), args.timeout))
    if args.pytest:
        checks.append(check_pytest(args.pytest, args.timeout, args.pytest_arg or []))
    if args.policy_staged:
        checks.append(_run_policy(root, ["validate-staged"], args.timeout))
    for msg in args.policy_message or []:
        checks.append(_run_policy(root, ["validate-commit-msg", "--message", msg], args.timeout))
    ok = all(c["ok"] for c in checks)
    return {"schema": "mitsake-harness-check/v1", "ok": ok, "checks": checks,
            "passed": sum(1 for c in checks if c["ok"]), "total": len(checks)}


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    ap.add_argument("--py", action="append", default=[], help="Python file syntax check (repeatable)")
    ap.add_argument("--js", action="append", default=[], help="JavaScript file syntax check (repeatable)")
    ap.add_argument("--pytest", action="append", default=[], help="pytest target path (all --pytest in one run)")
    ap.add_argument("--pytest-arg", action="append", default=[], help="extra pytest argument (e.g. -k)")
    ap.add_argument("--policy-staged", action="store_true", help="validate currently staged git content")
    ap.add_argument("--policy-message", action="append", default=[], help="validate Conventional Commit message")
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    t0 = time.perf_counter()
    result = run_checks(Path(args.root), args)
    result["elapsed_seconds"] = round(time.perf_counter() - t0, 2)
    if args.json:
        print(json.dumps(result, separators=(",", ":")))
    else:
        for c in result["checks"]:
            target = c["target"] if isinstance(c["target"], str) else ", ".join(c["target"])
            print(f"[{c['status']}] {c['kind']} {target}: {c['summary']}")
        print(f"RESULT {'PASS' if result['ok'] else 'FAIL'} ({result['passed']}/{result['total']}) "
              f"in {result['elapsed_seconds']}s")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
