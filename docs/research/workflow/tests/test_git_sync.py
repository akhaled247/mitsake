#!/usr/bin/env python3
"""Isolated tests for guarded Git sync and commit-range policy checks."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WORKFLOW = HERE.parent
TOOLS = ROOT / "docs" / "research" / "tools"
sys.path.insert(0, str(WORKFLOW))
sys.path.insert(0, str(TOOLS))
import git_sync as GS  # noqa: E402
import version_control_policy as VCP  # noqa: E402


def run_git(cwd: Path, *args: str, check: bool = True, env=None) -> subprocess.CompletedProcess:
    r = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, check=False,
    )
    if check and r.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed rc={r.returncode}: {r.stderr}\n{r.stdout}")
    return r


def make_repo_with_remote():
    tmp = Path(tempfile.mkdtemp(prefix="mitsake-git-sync-test-"))
    bare = tmp / "remote.git"
    work = tmp / "work"
    subprocess.run(["git", "init", "--bare", "--initial-branch=develop", str(bare)], check=True,
                   capture_output=True, text=True)
    subprocess.run(["git", "init", "-b", "develop", str(work)], check=True,
                   capture_output=True, text=True)
    run_git(work, "config", "user.name", "Fixture User")
    run_git(work, "config", "user.email", "fixture@example.invalid")
    run_git(work, "config", "commit.gpgsign", "false")
    (work / "README.md").write_text("# fixture\n", encoding="utf-8")
    run_git(work, "add", "README.md")
    run_git(work, "commit", "-m", "docs: initial fixture")
    remote_url = bare.resolve().as_uri()
    run_git(work, "remote", "add", "origin", remote_url)
    run_git(work, "push", "-u", "origin", "develop")
    policy = {
        "schema": GS.POLICY_SCHEMA,
        "authorized_remote": "origin",
        "authorized_remote_url": remote_url,
        "protected_branches": ["main"],
        "branch_designations": {
            "protected_integration": ["main"],
            "development": ["develop"],
            "harness": ["harness/*"],
        },
        "allowed_branch_patterns": ["develop", "harness/*"],
        "explicit_research_branches": [],
        "allow_branch_creation": True,
        "min_interval_seconds": 1800,
        "max_retries": 2,
        "retry_backoff_seconds": 0,
        "require_allowed_branch": True,
        "owner_retains_merge_control": True,
        "prohibited_operations": ["stage", "commit", "pull", "merge", "rebase", "force-push"],
    }
    policy_path = tmp / "policy.json"
    policy_path.write_text(json.dumps(policy, indent=2), encoding="utf-8")
    state_dir = tmp / "state"
    return tmp, bare, work, policy_path, state_dir


def make_commit(work: Path, rel: str, content: str, message: str, no_verify: bool = False):
    p = work / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    run_git(work, "add", rel)
    args = ["commit", "-m", message]
    if no_verify:
        args.append("--no-verify")
    r = subprocess.run(["git", "-C", str(work), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise AssertionError(f"commit failed: {r.stderr}\n{r.stdout}")
    return run_git(work, "rev-parse", "HEAD").stdout.strip()


def remote_head(bare: Path, branch: str = "develop") -> str:
    r = run_git(bare, "rev-parse", f"refs/heads/{branch}", check=False)
    return r.stdout.strip() if r.returncode == 0 else ""


class CommitRangePolicyTests(unittest.TestCase):
    def test_range_validation_accepts_compliant_and_rejects_violations(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        base = remote_head(bare)
        good = make_commit(work, "notes/a.txt", "hello\n", "docs(test): add compliant note")
        self.assertEqual(VCP.validate_commit_range(work, base, "HEAD"), [])
        self.assertEqual(VCP.validate_commits(work, [good]), [])

        bad_msg = make_commit(work, "notes/b.txt", "b\n", "bad message", no_verify=True)
        errs = VCP.validate_commits(work, [bad_msg])
        self.assertTrue(any("Conventional Commits" in e or "subject" in e for e in errs), errs)

        attr = make_commit(work, "notes/c.txt", "c\n", "docs(test): valid subject")
        # Validate a crafted attribution message directly via commit message parser.
        msg = "docs(test): valid subject\n\nCo-authored-by: Example <x@example.com>\n"
        self.assertTrue(VCP.validate_commit_message(msg))

    def test_commit_secret_and_restricted_path_detection(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        base = remote_head(bare)
        secret_val = "A" * 24
        make_commit(work, "notes/config.txt", "password: " + secret_val + "\n",
                    "docs(test): add config fixture")
        errs = VCP.validate_commit_range(work, base, "HEAD")
        self.assertTrue(any("possible hard-coded credential assignment" in e for e in errs), errs)

        # separate repo for restricted lexicon path
        tmp2, bare2, work2, policy2, state2 = make_repo_with_remote()
        base2 = remote_head(bare2)
        make_commit(work2, "mitsake/lexicons/nwl23.txt", "CAT\n", "docs(test): add restricted fixture")
        errs2 = VCP.validate_commit_range(work2, base2, "HEAD")
        self.assertTrue(any("restricted lexicon asset path" in e for e in errs2), errs2)


class GitSyncTests(unittest.TestCase):
    def test_up_to_date_and_pushed_without_modifying_worktree(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out["status"], "up_to_date")
        self.assertTrue((state / "state.json").is_file())
        self.assertFalse((state / "sync.lock").exists())

        new_head = make_commit(work, "src/feature.txt", "feature\n", "feat(engine): add sync test feature")
        (work / "dirty_untracked.txt").write_text("not for commit\n", encoding="utf-8")
        st_before = run_git(work, "status", "--porcelain").stdout
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out["status"], "pushed")
        self.assertEqual(remote_head(bare), new_head)
        st_after = run_git(work, "status", "--porcelain").stdout
        self.assertEqual(st_before, st_after)
        self.assertNotIn("dirty", run_git(bare, "ls-tree", "-r", "--name-only", "develop").stdout)
        state_data = json.loads((state / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(state_data["status"], "pushed")
        self.assertFalse(state_data["halted"])
        self.assertEqual(state_data["ahead_count"], 0)
        self.assertEqual(state_data["remote_head"], new_head)
        self.assertIn(new_head, state_data["last_pushed_commits"])

    def test_policy_violation_blocks_and_latches_until_clear(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        before = remote_head(bare)
        make_commit(work, "x.txt", "x\n", "bad commit message", no_verify=True)
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 1, out)
        self.assertEqual(out["status"], "blocked")
        self.assertEqual(out["stop_reason"], "policy_violation")
        self.assertEqual(remote_head(bare), before)
        st = eng.status()
        self.assertTrue(st["halted"])
        self.assertTrue(st["policy_violations"])
        rc2, out2 = eng.sync(force=True)
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(out2["status"], "skipped_halted")
        self.assertEqual(remote_head(bare), before)
        cleared = eng.clear_block()
        self.assertFalse(cleared["halted"])

    def test_divergence_stops_without_force_or_pull(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        make_commit(work, "local.txt", "local\n", "feat(engine): local commit")
        other = tmp / "other"
        subprocess.run(["git", "clone", str(bare), str(other)], check=True, capture_output=True, text=True)
        run_git(other, "config", "user.name", "Other User")
        run_git(other, "config", "user.email", "other@example.invalid")
        make_commit(other, "remote.txt", "remote\n", "feat(engine): remote commit")
        run_git(other, "push", "origin", "develop")
        remote_before = remote_head(bare)
        local_head = run_git(work, "rev-parse", "HEAD").stdout.strip()
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 1, out)
        self.assertEqual(out["status"], "blocked")
        self.assertIn(out["stop_reason"], ("remote_divergence", "remote_ahead"))
        self.assertTrue(out.get("halted"))
        self.assertEqual(remote_head(bare), remote_before)
        self.assertEqual(run_git(work, "rev-parse", "HEAD").stdout.strip(), local_head)

    def test_transient_network_retries_bounded_then_succeeds_or_errors(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        new_head = make_commit(work, "a.txt", "a\n", "feat(engine): retry test")
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        real = eng.git
        calls = {"ls": 0}

        def flaky(args, timeout=120):
            if args and args[0] == "ls-remote":
                calls["ls"] += 1
                if calls["ls"] <= 2:
                    return GS.GitResult(128, "", "fatal: unable to access: Could not resolve host: github.com")
            return real(args, timeout)

        eng.git = flaky
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out["status"], "pushed")
        self.assertEqual(calls["ls"], 3)
        self.assertEqual(remote_head(bare), new_head)

        # Exhausted retries -> non-halted error state, no push
        tmp2, bare2, work2, policy2, state2 = make_repo_with_remote()
        make_commit(work2, "b.txt", "b\n", "feat(engine): transient failure test")
        before2 = remote_head(bare2)
        eng2 = GS.GitSync(work2, policy_path=policy2, state_dir=state2, sleep_func=lambda _: None,
                          max_retries=2)
        real2 = eng2.git
        cnt = {"n": 0, "push": 0}

        def always_down(args, timeout=120):
            if args and args[0] == "ls-remote":
                cnt["n"] += 1
                return GS.GitResult(128, "", "fatal: unable to access: Connection timed out")
            if args and args[0] == "push":
                cnt["push"] += 1
                raise AssertionError("push must not be called when remote query fails")
            return real2(args, timeout)

        eng2.git = always_down
        rc2, out2 = eng2.sync(force=True)
        self.assertEqual(rc2, 1, out2)
        self.assertEqual(out2["status"], "error")
        self.assertEqual(out2["stop_reason"], "transient_network_error")
        self.assertEqual(cnt["n"], 3)
        self.assertEqual(cnt["push"], 0)
        st2 = eng2.status()
        self.assertFalse(st2["halted"])
        self.assertEqual(st2["consecutive_failures"], 1)
        self.assertEqual(remote_head(bare2), before2)

    def test_throttle_skips_non_due_and_force_overrides(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 0, out)
        new_head = make_commit(work, "c.txt", "c\n", "feat(engine): throttled commit")
        rc2, out2 = eng.sync()
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(out2["status"], "skipped_throttled")
        self.assertNotEqual(remote_head(bare), new_head)
        rc3, out3 = eng.sync(force=True)
        self.assertEqual(rc3, 0, out3)
        self.assertEqual(out3["status"], "pushed")
        self.assertEqual(remote_head(bare), new_head)

    def test_unauthorized_branch_and_url_mismatch_block(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        run_git(work, "checkout", "-b", "feature/nope")
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 1, out)
        self.assertEqual(out["stop_reason"], "branch_not_authorized")
        self.assertTrue(out["halted"])

        tmp2, bare2, work2, policy2, state2 = make_repo_with_remote()
        policy2.write_text(json.dumps({
            "schema": GS.POLICY_SCHEMA,
            "authorized_remote": "origin",
            "authorized_remote_url": "https://github.com/example/wrong.git",
            "protected_branches": ["main"],
            "branch_designations": {"protected_integration": ["main"], "development": ["develop"],
                                     "harness": ["harness/*"]},
            "allowed_branch_patterns": ["develop", "harness/*"],
            "explicit_research_branches": [],
            "min_interval_seconds": 1800,
            "max_retries": 0,
            "retry_backoff_seconds": 0,
            "allow_branch_creation": False,
            "owner_retains_merge_control": True,
        }), encoding="utf-8")
        eng2 = GS.GitSync(work2, policy_path=policy2, state_dir=state2, sleep_func=lambda _: None)
        rc2, out2 = eng2.sync(force=True)
        self.assertEqual(rc2, 1, out2)
        self.assertEqual(out2["stop_reason"], "remote_url_mismatch")

    def test_protected_main_rejected_even_when_commits_are_compliant(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        base = remote_head(bare)
        run_git(work, "push", "origin", "develop:refs/heads/main")
        run_git(work, "checkout", "-b", "main", "develop")
        new_head = make_commit(work, "compliant.txt", "compliant\n",
                               "feat(engine): compliant commit on protected branch")
        self.assertEqual(VCP.validate_commits(work, [new_head]), [])
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 1, out)
        self.assertEqual(out["status"], "blocked")
        self.assertEqual(out["stop_reason"], "protected_branch")
        self.assertTrue(out["halted"])
        self.assertEqual(remote_head(bare, "main"), base)
        self.assertEqual(remote_head(bare, "develop"), base)
        st = eng.status()
        self.assertEqual(st["branch"], "main")
        self.assertEqual(st["branch_role"], "protected_integration")
        self.assertIn("main", st["protected_branches"])
        self.assertIn("never pushes to main", st["last_error"])

    def test_explicit_research_branch_designation_required(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        data = json.loads(policy.read_text(encoding="utf-8"))
        data["explicit_research_branches"] = ["research/exp1"]
        policy.write_text(json.dumps(data, indent=2), encoding="utf-8")
        # designated research branch allowed
        run_git(work, "checkout", "-b", "research/exp1", "develop")
        make_commit(work, "research1.txt", "r1\n", "research(engine): designated experiment branch change")
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out["status"], "pushed")
        self.assertEqual(remote_head(bare, "research/exp1"), out["local_head"])
        # non-designated research branch blocked
        run_git(work, "checkout", "-b", "research/exp2", "develop")
        make_commit(work, "research2.txt", "r2\n", "research(engine): undesignated experiment branch change")
        eng2 = GS.GitSync(work, policy_path=policy, state_dir=tmp / "state2", sleep_func=lambda _: None)
        rc2, out2 = eng2.sync(force=True)
        self.assertEqual(rc2, 1, out2)
        self.assertEqual(out2["stop_reason"], "branch_not_authorized")
        self.assertEqual(remote_head(bare, "research/exp2"), "")
        self.assertTrue(out2["halted"])

    def test_policy_rejects_allow_pattern_matching_protected_main(self):
        tmp, bare, work, policy, state = make_repo_with_remote()
        data = json.loads(policy.read_text(encoding="utf-8"))
        data["allowed_branch_patterns"] = ["develop", "harness/*", "main"]
        policy.write_text(json.dumps(data, indent=2), encoding="utf-8")
        eng = GS.GitSync(work, policy_path=policy, state_dir=state, sleep_func=lambda _: None)
        self.assertIsNotNone(eng.policy_error)
        self.assertIn("protected", eng.policy_error.lower())
        rc, out = eng.sync(force=True)
        self.assertEqual(rc, 1, out)
        self.assertEqual(out["stop_reason"], "policy_invalid")

    def test_repository_policy_and_scheduler_wrapper(self):
        eng = GS.GitSync(ROOT, state_dir=Path(tempfile.mkdtemp(prefix="mitsake-git-sync-root-")))
        self.assertIsNone(eng.policy_error)
        self.assertEqual(eng.policy["authorized_remote"], "origin")
        self.assertEqual(eng.policy["authorized_remote_url"], "https://github.com/akhaled247/mitsake.git")
        self.assertIn("develop", eng.policy["allowed_branch_patterns"])
        self.assertIn("harness/*", eng.policy["allowed_branch_patterns"])
        self.assertNotIn("main", eng.policy["allowed_branch_patterns"])
        self.assertIn("main", eng.policy["protected_branches"])
        self.assertIsNone(GS._branch_role("main", eng.policy))
        self.assertEqual(GS._branch_role("develop", eng.policy), "development")
        self.assertEqual(GS._branch_role("harness/demo", eng.policy), "harness")
        self.assertIsNone(GS._branch_role("research/demo", eng.policy))
        self.assertTrue(eng.policy["owner_retains_merge_control"])
        wrapper = (ROOT / "docs" / "research" / "persistence" / "scheduled_tick.cmd").read_text(encoding="utf-8")
        self.assertIn("git_sync.py", wrapper)
        self.assertIn("--action sync --min-interval-seconds 1800", wrapper)
        self.assertIn("Mitsake\\git_sync", wrapper)


if __name__ == "__main__":
    unittest.main(verbosity=2)
