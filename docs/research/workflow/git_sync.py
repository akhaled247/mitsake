#!/usr/bin/env python3
"""Guarded unattended Git synchronization for Mitsake.

Pushes only existing, policy-compliant fast-forward commits on designated
development/harness branches to the existing authorized GitHub remote. Never
stages, commits, pulls, merges, rebases, force-pushes, resets, switches branches,
or modifies working-tree/index contents. State/log live outside the repository.
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DEFAULT / "docs" / "research" / "tools"))
import version_control_policy as VCP  # noqa: E402

STATE_SCHEMA = "mitsake-git-sync-state/v1"
POLICY_SCHEMA = "mitsake-git-sync-policy/v2"
DEFAULT_POLICY_REL = "docs/research/workflow/git_sync_policy.json"


@dataclasses.dataclass
class GitResult:
    returncode: int
    stdout: str = ""
    stderr: str = ""


def default_state_dir() -> Path:
    override = os.environ.get("MITSAKE_GIT_SYNC_STATE_DIR")
    if override:
        return Path(override).expanduser()
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "Mitsake" / "git_sync"
    return Path.home() / ".local" / "share" / "mitsake" / "git_sync"


def default_git_runner(repo: Path, args: list[str], timeout: float = 120.0) -> GitResult:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.setdefault("GCM_INTERACTIVE", "Never")
    try:
        r = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, env=env, check=False,
        )
        return GitResult(r.returncode, r.stdout or "", r.stderr or "")
    except subprocess.TimeoutExpired as exc:
        return GitResult(124, (exc.stdout or "") if isinstance(exc.stdout, str) else "",
                         "operation timed out")
    except OSError as exc:
        return GitResult(127, "", str(exc))


def utc_now() -> tuple[str, int]:
    now = datetime.datetime.now(datetime.timezone.utc)
    ms = int(now.timestamp() * 1000)
    return now.replace(microsecond=0).isoformat().replace("+00:00", "Z"), ms


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_write_json(path: Path, obj: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False, sort_keys=False)
            f.write("\n")
        os.replace(tmp, path)
    finally:
        try:
            if os.path.exists(tmp):
                os.unlink(tmp)
        except OSError:
            pass


def _matches_any(branch: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(branch, p) for p in patterns)


def _branch_role(branch: str, policy: dict[str, Any]) -> str | None:
    if not branch or branch.startswith("-") or ".." in branch:
        return None
    protected = policy.get("protected_branches") or []
    if _matches_any(branch, protected):
        return None
    explicit = policy.get("explicit_research_branches") or []
    if branch in explicit:
        return "research_explicit"
    patterns = policy.get("allowed_branch_patterns") or []
    if not _matches_any(branch, patterns):
        return None
    designations = policy.get("branch_designations") or {}
    if _matches_any(branch, designations.get("development") or []):
        return "development"
    if _matches_any(branch, designations.get("harness") or []):
        return "harness"
    return "allowed"


def _is_auth_error(text: str) -> bool:
    t = text.lower()
    return any(x in t for x in (
        "authentication failed", "permission denied", "returned error: 401",
        "returned error: 403", "could not read username", "terminal prompts disabled",
        "repository not found", "access denied", "invalid username or password",
        "invalid username or token", "not authorized", "authorization failed",
    ))


def _is_transient_network(text: str) -> bool:
    t = text.lower()
    if _is_auth_error(t):
        return False
    return any(x in t for x in (
        "could not resolve host", "failed to connect", "connection reset",
        "connection timed out", "operation timed out", "timed out", "rpc failed",
        "early eof", "unexpected disconnect", "remote end hung up",
        "network is unreachable", "temporary failure", "returned error: 500",
        "returned error: 502", "returned error: 503", "returned error: 504",
        "returned error: 429", "ssl", "tls", "proxy",
    ))


class SyncBlocked(Exception):
    def __init__(self, reason: str, message: str, *, halt: bool = True,
                 policy_violations: list[str] | None = None):
        super().__init__(message)
        self.reason = reason
        self.message = message
        self.halt = halt
        self.policy_violations = policy_violations or []


class GitSync:
    def __init__(self, repo: Path, *, policy_path: Path | None = None,
                 state_dir: Path | None = None, max_retries: int | None = None,
                 retry_backoff_seconds: float | None = None,
                 min_interval_seconds: int | None = None,
                 git_runner: Callable[[list[str], float], GitResult] | None = None,
                 sleep_func: Callable[[float], None] = time.sleep,
                 timeout: float = 120.0):
        self.repo = Path(repo).resolve()
        self.policy_path = Path(policy_path) if policy_path else (self.repo / DEFAULT_POLICY_REL)
        self.state_dir = Path(state_dir) if state_dir else default_state_dir()
        self.state_path = self.state_dir / "state.json"
        self.lock_path = self.state_dir / "sync.lock"
        self._max_retries_override = max_retries
        self._backoff_override = retry_backoff_seconds
        self._interval_override = min_interval_seconds
        self.sleep = sleep_func
        self.timeout = timeout
        self.git = git_runner or (lambda args, timeout=self.timeout: default_git_runner(self.repo, args, timeout))
        self.policy: dict[str, Any] | None = None
        self.policy_error: str | None = None
        self.policy_sha256: str | None = None
        try:
            self.policy = self._load_policy()
        except Exception as exc:
            self.policy_error = str(exc)

    def _load_policy(self) -> dict[str, Any]:
        if not self.policy_path.is_file():
            raise ValueError(f"missing policy file: {self.policy_path}")
        data = json.loads(self.policy_path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or data.get("schema") != POLICY_SCHEMA:
            raise ValueError("invalid git sync policy schema")
        remote = data.get("authorized_remote")
        url = data.get("authorized_remote_url")
        patterns = data.get("allowed_branch_patterns")
        if not isinstance(remote, str) or not remote.strip() or remote.startswith("-"):
            raise ValueError("policy authorized_remote invalid")
        if not isinstance(url, str) or not url.startswith(("https://", "http://", "file://", "/")):
            raise ValueError("policy authorized_remote_url invalid")
        if not isinstance(patterns, list) or not patterns or not all(isinstance(p, str) and p.strip() for p in patterns):
            raise ValueError("policy allowed_branch_patterns invalid")
        if any(p in ("*", "**") for p in patterns):
            raise ValueError("policy allowed_branch_patterns must not use wildcard-all")
        protected = data.get("protected_branches")
        if (not isinstance(protected, list) or not protected or
                not all(isinstance(p, str) and p.strip() and "*" not in p for p in protected) or
                "main" not in protected):
            raise ValueError("policy protected_branches must include exact protected branch 'main'")
        if any(_matches_any(p, protected) for p in patterns):
            raise ValueError("policy allowed_branch_patterns must never match a protected branch (main)")
        if "develop" not in patterns:
            raise ValueError("policy allowed_branch_patterns must include 'develop'")
        if not any(p.startswith("harness/") for p in patterns):
            raise ValueError("policy allowed_branch_patterns must include harness/* designation")
        explicit = data.get("explicit_research_branches", [])
        if not isinstance(explicit, list) or any(
            not isinstance(b, str) or not b.startswith("research/") or "*" in b or
            any(c.isspace() for c in b) or ".." in b for b in explicit
        ):
            raise ValueError("policy explicit_research_branches must be exact research/* names")
        if any(_matches_any(b, protected) for b in explicit):
            raise ValueError("policy explicit_research_branches cannot include a protected branch")
        designations = data.get("branch_designations")
        if not isinstance(designations, dict) or not isinstance(designations.get("development"), list) or not isinstance(designations.get("harness"), list):
            raise ValueError("policy branch_designations must define development and harness roles")
        for key in ("min_interval_seconds", "max_retries", "retry_backoff_seconds"):
            val = data.get(key)
            if not isinstance(val, (int, float)) or val < 0:
                raise ValueError(f"policy {key} invalid")
        if data.get("owner_retains_merge_control") is not True:
            raise ValueError("policy must preserve owner_retains_merge_control=true")
        self.policy_sha256 = sha256_file(self.policy_path)
        return data

    def read_state(self) -> dict[str, Any]:
        try:
            d = json.loads(self.state_path.read_text(encoding="utf-8-sig"))
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    def write_state(self, state: dict[str, Any]) -> None:
        atomic_write_json(self.state_path, state)

    def acquire_lock(self, stale_seconds: int = 900) -> bool:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        if self.lock_path.exists():
            try:
                age = time.time() - self.lock_path.stat().st_mtime
            except OSError:
                age = 0
            if age > stale_seconds:
                try:
                    self.lock_path.unlink()
                except OSError:
                    pass
            else:
                return False
        try:
            fd = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except OSError:
            return False
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(), "started_at_ms": int(time.time() * 1000)}, f)
        return True

    def release_lock(self) -> None:
        try:
            self.lock_path.unlink()
        except OSError:
            pass

    def _remote_call(self, args: list[str]) -> tuple[GitResult, int, bool]:
        assert self.policy is not None
        retries = int(self._max_retries_override if self._max_retries_override is not None else self.policy.get("max_retries", 3))
        backoff = float(self._backoff_override if self._backoff_override is not None else self.policy.get("retry_backoff_seconds", 2.0))
        retries = max(0, min(retries, 10))
        backoff = max(0.0, min(backoff, 60.0))
        last = GitResult(1, "", "no attempt made")
        total = 1 + retries
        for attempt in range(1, total + 1):
            res = self.git(args)
            last = res
            if res.returncode == 0:
                return res, attempt, False
            text = f"{res.stdout}\n{res.stderr}"
            if attempt >= total or not _is_transient_network(text):
                return res, attempt, _is_transient_network(text)
            delay = min(60.0, backoff * (2 ** (attempt - 1)))
            if delay > 0:
                self.sleep(delay)
        return last, total, _is_transient_network(last.stdout + "\n" + last.stderr)

    def _base_state(self, prev: dict[str, Any]) -> dict[str, Any]:
        state = {
            "schema": STATE_SCHEMA,
            "branch": prev.get("branch"),
            "remote": (self.policy or {}).get("authorized_remote", prev.get("remote")),
            "status": prev.get("status", "unknown"),
            "halted": bool(prev.get("halted", False)),
            "stop_reason": prev.get("stop_reason"),
            "last_attempt_at": prev.get("last_attempt_at"),
            "last_attempt_at_ms": prev.get("last_attempt_at_ms", 0),
            "last_success_at": prev.get("last_success_at"),
            "last_push_at": prev.get("last_push_at"),
            "last_pushed_commits": prev.get("last_pushed_commits", []),
            "last_error": prev.get("last_error"),
            "consecutive_failures": int(prev.get("consecutive_failures", 0)),
            "policy_violations": prev.get("policy_violations", []),
            "owner_retains_merge_control": True,
        }
        return state

    def sync(self, *, dry_run: bool = False, force: bool = False,
             min_interval_seconds: int | None = None) -> tuple[int, dict[str, Any]]:
        now_iso, now_ms = utc_now()
        prev = self.read_state()
        if prev.get("halted"):
            out = {"ok": True, "status": "skipped_halted", "halted": True,
                   "stop_reason": prev.get("stop_reason"), "last_error": prev.get("last_error"),
                   "branch": prev.get("branch")}
            return 0, out
        if not dry_run and not force:
            interval = min_interval_seconds if min_interval_seconds is not None else (
                self._interval_override if self._interval_override is not None else (self.policy or {}).get("min_interval_seconds", 1800))
            last_ms = int(prev.get("last_attempt_at_ms") or 0)
            if last_ms and (now_ms - last_ms) < int(interval) * 1000:
                return 0, {"ok": True, "status": "skipped_throttled",
                           "next_due_at_ms": last_ms + int(interval) * 1000,
                           "branch": prev.get("branch")}
        if not dry_run and not self.acquire_lock():
            return 0, {"ok": True, "status": "skipped_lock_busy"}
        try:
            state = self._base_state(prev)
            state.update({"updated_at": now_iso, "last_attempt_at": now_iso,
                          "last_attempt_at_ms": now_ms, "policy_file": str(self.policy_path),
                          "policy_sha256": self.policy_sha256})
            try:
                result = self._sync_locked(state, dry_run=dry_run, now_iso=now_iso, now_ms=now_ms)
                if not dry_run:
                    state["updated_at"] = now_iso
                    self.write_state(state)
                return (0 if result.get("ok", True) else 1), result
            except SyncBlocked as exc:
                state.update({
                    "status": "blocked", "halted": bool(exc.halt), "stop_reason": exc.reason,
                    "last_error": exc.message[:1000], "policy_violations": exc.policy_violations[:20],
                })
                if exc.halt:
                    state["consecutive_failures"] = int(state.get("consecutive_failures", 0)) + 1
                else:
                    state["consecutive_failures"] = int(state.get("consecutive_failures", 0)) + 1
                if not dry_run:
                    self.write_state(state)
                return 1, {"ok": False, "status": state["status"], "halted": state["halted"],
                           "stop_reason": exc.reason, "error": exc.message,
                           "policy_violations": exc.policy_violations[:20], "branch": state.get("branch")}
        finally:
            if not dry_run:
                self.release_lock()

    def _sync_locked(self, state: dict[str, Any], *, dry_run: bool,
                     now_iso: str, now_ms: int) -> dict[str, Any]:
        if self.policy_error or self.policy is None:
            raise SyncBlocked("policy_invalid", f"git sync policy invalid: {self.policy_error}")
        policy = self.policy
        remote = str(policy["authorized_remote"])
        expected_url = str(policy["authorized_remote_url"]).rstrip("/")
        patterns = list(policy["allowed_branch_patterns"])
        state["remote"] = remote

        br = self.git(["symbolic-ref", "--quiet", "--short", "HEAD"])
        if br.returncode != 0 or not br.stdout.strip():
            raise SyncBlocked("detached_head", "repository is not on a named branch")
        branch = br.stdout.strip()
        state["branch"] = branch
        protected = list(policy["protected_branches"])
        state["protected_branches"] = protected
        state["branch_designations"] = policy.get("branch_designations")
        if _matches_any(branch, protected):
            state["branch_role"] = "protected_integration"
            raise SyncBlocked("protected_branch",
                              f"branch {branch!r} is the protected integration branch; automatic sync "
                              f"never pushes to main (allowed={patterns}; explicit_research={policy.get('explicit_research_branches', [])})")
        role = _branch_role(branch, policy)
        if not role:
            raise SyncBlocked("branch_not_authorized",
                              f"branch {branch!r} is not designated for sync; allowed={patterns}; "
                              f"explicit_research={policy.get('explicit_research_branches', [])}")
        state["branch_role"] = role
        url_res = self.git(["remote", "get-url", remote])
        if url_res.returncode != 0:
            raise SyncBlocked("remote_missing", f"authorized remote {remote!r} not configured: {url_res.stderr.strip()}")
        actual_url = url_res.stdout.strip()
        if actual_url.rstrip("/") != expected_url:
            raise SyncBlocked("remote_url_mismatch",
                              f"remote {remote!r} URL {actual_url!r} does not match authorized {expected_url!r}")
        head_res = self.git(["rev-parse", "HEAD"])
        if head_res.returncode != 0 or not head_res.stdout.strip():
            raise SyncBlocked("no_head", "cannot resolve local HEAD")
        local_head = head_res.stdout.strip()
        state["local_head"] = local_head

        ls_args = ["ls-remote", "--heads", remote, f"refs/heads/{branch}"]
        ls_res, attempts, transient = self._remote_call(ls_args)
        state["attempts_last_run"] = attempts
        if ls_res.returncode != 0:
            text = (ls_res.stdout + "\n" + ls_res.stderr).strip()
            if transient:
                state["status"] = "error"
                state["halted"] = False
                state["stop_reason"] = "transient_network_error"
                state["last_error"] = text[:1000]
                state["consecutive_failures"] = int(state.get("consecutive_failures", 0)) + 1
                return {"ok": False, "status": "error", "stop_reason": "transient_network_error",
                        "error": text[:1000], "attempts": attempts, "branch": branch}
            reason = "remote_auth_failed" if _is_auth_error(text) else "remote_query_failed"
            raise SyncBlocked(reason, f"ls-remote failed: {text[:900]}")
        remote_head = None
        for line in ls_res.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[1] == f"refs/heads/{branch}":
                if len(parts[0]) == 40 and all(c in "0123456789abcdefABCDEF" for c in parts[0]):
                    remote_head = parts[0].lower()
                else:
                    raise SyncBlocked("remote_query_invalid", f"unexpected ls-remote output: {line[:200]}")
        state["remote_head"] = remote_head

        if remote_head and remote_head == local_head:
            state.update({"status": "up_to_date", "halted": False, "stop_reason": None,
                          "last_error": None, "ahead_count": 0, "consecutive_failures": 0,
                          "last_success_at": now_iso, "policy_violations": []})
            return {"ok": True, "status": "up_to_date", "branch": branch, "remote": remote,
                    "local_head": local_head, "remote_head": remote_head, "ahead_count": 0}

        if remote_head:
            anc = self.git(["merge-base", "--is-ancestor", remote_head, local_head])
            if anc.returncode != 0:
                local_anc = self.git(["merge-base", "--is-ancestor", local_head, remote_head])
                reason = "remote_ahead" if local_anc.returncode == 0 else "remote_divergence"
                msg = f"local {local_head[:12]} cannot fast-forward remote {remote_head[:12]} ({reason}); manual resolution required"
                state["remote_head"] = remote_head
                raise SyncBlocked(reason, msg)
            rev = self.git(["rev-list", "--reverse", f"{remote_head}..{local_head}"])
        else:
            if not policy.get("allow_branch_creation", False):
                raise SyncBlocked("remote_branch_missing",
                                  f"remote branch {branch!r} does not exist and branch creation is disabled")
            rev = self.git(["rev-list", "--reverse", local_head, "--not", f"--remotes={remote}"])
        if rev.returncode != 0:
            raise SyncBlocked("commit_list_failed", f"cannot enumerate unpushed commits: {rev.stderr.strip()}")
        commits = [c.strip() for c in rev.stdout.splitlines() if c.strip()]
        state["ahead_count"] = len(commits)
        state["commits_to_push"] = commits[:100]
        if not commits and remote_head:
            state.update({"status": "up_to_date", "halted": False, "stop_reason": None,
                          "last_error": None, "last_success_at": now_iso, "consecutive_failures": 0})
            return {"ok": True, "status": "up_to_date", "branch": branch, "ahead_count": 0}

        violations = VCP.validate_commits(self.repo, commits)
        if violations:
            state["ahead_count"] = len(commits)
            raise SyncBlocked("policy_violation",
                              f"{len(violations)} compliance violation(s) in unpushed commits: {violations[0]}",
                              policy_violations=violations)

        if dry_run:
            return {"ok": True, "status": "dry_run_would_push" if (commits or not remote_head) else "up_to_date",
                    "branch": branch, "remote": remote, "local_head": local_head,
                    "remote_head": remote_head, "commits_to_push": commits[:100],
                    "ahead_count": len(commits), "policy_ok": True, "dry_run": True}

        push_args = ["push", "--porcelain", "--no-recurse-submodules", remote,
                     f"refs/heads/{branch}:refs/heads/{branch}"]
        push_res, push_attempts, push_transient = self._remote_call(push_args)
        state["attempts_last_run"] = push_attempts
        if push_res.returncode != 0:
            text = (push_res.stdout + "\n" + push_res.stderr).strip()
            low = text.lower()
            if "[rejected]" in low or "non-fast-forward" in low or "fetch first" in low:
                raise SyncBlocked("remote_divergence", f"push rejected (non-fast-forward/divergence): {text[:900]}")
            if push_transient:
                state["status"] = "error"
                state["halted"] = False
                state["stop_reason"] = "transient_network_error"
                state["last_error"] = text[:1000]
                state["consecutive_failures"] = int(state.get("consecutive_failures", 0)) + 1
                return {"ok": False, "status": "error", "stop_reason": "transient_network_error",
                        "error": text[:1000], "attempts": push_attempts, "branch": branch}
            if _is_auth_error(text):
                raise SyncBlocked("push_auth_failed", f"push authentication failed: {text[:900]}")
            if "hook declined" in low or "pre-push" in low:
                raise SyncBlocked("policy_hook_rejected", f"pre-push hook rejected sync: {text[:900]}")
            state["status"] = "error"
            state["halted"] = False
            state["stop_reason"] = "push_failed"
            state["last_error"] = text[:1000]
            state["consecutive_failures"] = int(state.get("consecutive_failures", 0)) + 1
            return {"ok": False, "status": "error", "stop_reason": "push_failed",
                    "error": text[:1000], "attempts": push_attempts, "branch": branch}

        state.update({
            "status": "pushed", "halted": False, "stop_reason": None, "last_error": None,
            "policy_violations": [], "consecutive_failures": 0, "ahead_count": 0,
            "commit_count_pushed": len(commits), "pushed_commits": commits[:100],
            "last_pushed_commits": commits[:100], "last_push_at": now_iso,
            "last_success_at": now_iso, "local_head": local_head, "remote_head": local_head,
        })
        return {"ok": True, "status": "pushed", "branch": branch, "remote": remote,
                "local_head": local_head, "pushed_commits": commits[:100],
                "ahead_count": 0, "attempts": push_attempts}

    def clear_block(self) -> dict[str, Any]:
        now_iso, now_ms = utc_now()
        prev = self.read_state()
        state = self._base_state(prev)
        state.update({
            "updated_at": now_iso, "status": "cleared", "halted": False,
            "stop_reason": None, "last_error": None, "policy_violations": [],
            "consecutive_failures": 0, "cleared_at": now_iso, "halted_at": None,
        })
        self.write_state(state)
        return state

    def status(self) -> dict[str, Any]:
        state = self.read_state()
        return state if state else {"schema": STATE_SCHEMA, "available": False,
                                    "state_path": str(self.state_path),
                                    "reason": "no sync state yet"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--action", choices=["sync", "status", "clear-block"], default="sync")
    ap.add_argument("--repo", default=str(ROOT_DEFAULT))
    ap.add_argument("--policy", default=None)
    ap.add_argument("--state-dir", default=None)
    ap.add_argument("--min-interval-seconds", type=int, default=None)
    ap.add_argument("--max-retries", type=int, default=None)
    ap.add_argument("--retry-backoff-seconds", type=float, default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    engine = GitSync(
        Path(args.repo), policy_path=Path(args.policy) if args.policy else None,
        state_dir=Path(args.state_dir) if args.state_dir else None,
        max_retries=args.max_retries, retry_backoff_seconds=args.retry_backoff_seconds,
        min_interval_seconds=args.min_interval_seconds,
    )
    if args.action == "status":
        print(json.dumps(engine.status(), indent=2, ensure_ascii=False))
        return 0
    if args.action == "clear-block":
        print(json.dumps(engine.clear_block(), indent=2, ensure_ascii=False))
        return 0
    code, out = engine.sync(dry_run=args.dry_run, force=args.force,
                            min_interval_seconds=args.min_interval_seconds)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
