#!/usr/bin/env python3
"""Isolated textual mutation probe for targeted test-discrimination checks.

Stdlib-only. Creates a detached temporary git worktree from a clean repository,
applies one mutation at a time inside that temporary worktree, runs the supplied
test command, restores the file from git, and reports detected/surviving mutants.
Never mutates the active checkout; refuses dirty repositories unless --allow-dirty
is passed (worktree is still created from HEAD only).

Mutation spec JSON:
{
  "mutations": [
    {"id": "M1", "file": "src/foo.py", "find": "a < b", "replace": "a <= b", "description": "..."}
  ]
}
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(cmd, cwd, timeout=None):
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        r = subprocess.run(cmd, cwd=str(cwd), shell=True, capture_output=True, text=True, timeout=timeout, env=env)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "TIMEOUT"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--test-cmd", required=True)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--out", default=None, help="optional summary JSON output; per-mutant JSONL written beside it")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args()

    repo = str(Path(args.repo).resolve())
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    mutations = spec.get("mutations") if isinstance(spec, dict) else spec
    if not isinstance(mutations, list) or not mutations:
        raise SystemExit("spec must contain a non-empty mutations list")

    status = subprocess.run(["git", "-C", repo, "status", "--porcelain"], capture_output=True, text=True)
    if status.returncode != 0:
        raise SystemExit(f"not a git repo: {repo}")
    if status.stdout.strip() and not args.allow_dirty:
        raise SystemExit("refusing dirty repo; commit/stash intentionally or pass --allow-dirty (worktree still uses HEAD)")

    base_sha = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    tmp_parent = tempfile.mkdtemp(prefix="mitsake-mutation-")
    wt = os.path.join(tmp_parent, "wt")
    wt_path = Path(wt)
    results = []
    try:
        add = subprocess.run(["git", "-C", repo, "worktree", "add", "--detach", wt, "HEAD"], capture_output=True, text=True)
        if add.returncode != 0:
            raise SystemExit(f"git worktree add failed: {add.stderr.strip()}")
        for m in mutations:
            mid = str(m.get("id") or f"mutant-{len(results)+1}")
            rel = m.get("file") or m.get("path")
            find = m.get("find")
            replace = m.get("replace", "")
            if not rel or find is None:
                results.append({"id": mid, "status": "invalid_spec", "detected": None, "error": "file/find required"})
                continue
            target = (wt_path / rel).resolve()
            try:
                target.relative_to(wt_path.resolve())
            except ValueError:
                results.append({"id": mid, "status": "invalid_path", "detected": None, "error": "path escapes worktree"})
                continue
            if not target.is_file():
                results.append({"id": mid, "status": "missing_file", "detected": None, "error": rel})
                continue
            original_bytes = target.read_bytes()
            original = original_bytes.decode("utf-8")
            count = original.count(find)
            if count == 0:
                results.append({"id": mid, "status": "not_applied", "detected": None, "error": "find text not found"})
                continue
            mutated = original.replace(find, replace, 1)
            if mutated == original:
                results.append({"id": mid, "status": "not_applied", "detected": None, "error": "replacement identical"})
                continue
            target.write_bytes(mutated.encode("utf-8"))
            rc, out = run(args.test_cmd, wt_path, timeout=args.timeout)
            detected = rc != 0
            results.append({
                "id": mid,
                "file": rel,
                "description": m.get("description", ""),
                "find_occurrences": count,
                "detected": detected,
                "test_exit_code": rc,
                "status": "detected" if detected else "survived",
                "output_tail": out[-1200:],
            })
            # restore exact original bytes before next mutant
            target.write_bytes(original_bytes)
        summary = {
            "repo": repo,
            "base_sha": base_sha,
            "test_cmd": args.test_cmd,
            "mutants": results,
            "mutants_generated": len(results),
            "mutants_detected": sum(1 for r in results if r.get("detected") is True),
            "mutants_survived": sum(1 for r in results if r.get("detected") is False),
            "mutants_not_applied_or_error": sum(1 for r in results if r.get("detected") is None),
        }
        if args.out:
            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
            with open(str(out_path) + ".mutants.jsonl", "w", encoding="utf-8") as f:
                for r in results:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(json.dumps({k: v for k, v in summary.items() if k != "mutants"}, indent=2))
        for r in results:
            print(f"{r['id']}: {r['status']} (exit={r.get('test_exit_code')})")
        return 0 if summary["mutants_not_applied_or_error"] == 0 else 1
    finally:
        subprocess.run(["git", "-C", repo, "worktree", "remove", "--force", wt], capture_output=True, text=True)
        if os.path.exists(wt):
            shutil.rmtree(wt, ignore_errors=True)
        shutil.rmtree(tmp_parent, ignore_errors=True)
        subprocess.run(["git", "-C", repo, "worktree", "prune"], capture_output=True, text=True)


if __name__ == "__main__":
    sys.exit(main())
