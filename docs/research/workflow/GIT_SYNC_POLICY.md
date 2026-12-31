# Unattended Git synchronization policy

Status: active corrected owner authorization (2026-12-26). Reference
implementation: [`git_sync.py`](git_sync.py), machine policy
[`git_sync_policy.json`](git_sync_policy.json), scheduling wrapper
[`../persistence/scheduled_tick.cmd`](../persistence/scheduled_tick.cmd).

## Authorization, branch roles, and scope

The repository owner explicitly authorized unattended Git pushes to the
**existing authorized GitHub remote** for designated non-main development
branches:

- Remote: `origin` = `https://github.com/akhaled247/mitsake.git`.
- **`main` is the protected integration branch.** Automatic synchronization
  **NEVER pushes directly to `main`**, even when all commits are fully
  policy-compliant. A policy pattern matching `main` is itself rejected as
  invalid. Main retains merge control with the owner: integration into `main`
  occurs only through reviewed pull requests and explicit owner approval. No
  automatic merging, PR creation, rebasing, or direct pushing to `main`.
- **`develop`** is the primary continuous engine-development branch. Routine
  engine development occurs here (or another designated development branch).
- **`harness/*`** are designated harness-development branches.
- **`neural-reset`** is the explicitly designated active neural-reset research
  branch (owner authorization 2026-12-30), allowed as an exact entry in
  `allowed_branch_patterns`.
- **`research/*`** branches may be used for isolated experimental development
  only when explicitly designated by exact branch name in
  `explicit_research_branches` in `git_sync_policy.json` (not wildcard/automatic).
  Undesignated `research/*` branches are refused (`branch_not_authorized`).
- The automatic push allowlist is therefore `develop`, `harness/*`,
  `neural-reset`, and exact entries in `explicit_research_branches`; everything
  else (including `main`) is refused and surfaced on the dashboard.
- Migration record: [`BRANCH_MIGRATION_2026-12-26.md`](BRANCH_MIGRATION_2026-12-26.md).

## What synchronization may and may not do

May:

1. Read repository state (current branch, local HEAD, remote configuration,
   changed paths/commit metadata) with read-only `git` commands.
2. Query remote branch head(s) with `git ls-remote` (no fetch/pull).
3. Fast-forward push **existing, already-committed** commits on the current
   allowed branch using plain non-force
   `git push --porcelain --no-recurse-submodules origin refs/heads/<branch>:refs/heads/<branch>`
   (normal hooks including pre-push run; never `--no-verify`).
4. Write local operational state/log outside the repository
   (`%LOCALAPPDATA%\Mitsake\git_sync\`, override `MITSAKE_GIT_SYNC_STATE_DIR`).

Must **not**:

- Push `main` or any protected branch under any circumstances.
- `git add`/stage, commit, amend, tag, pull, fetch, merge, rebase, reset,
  clean, checkout/switch branches, create/delete branches, or modify any
  working-tree/index/repository content.
- Force-push, use `+` refspecs, prune, push tags/other branches, bypass hooks, or
  rewrite history.
- Push when any unpushed commit fails policy validation: Conventional Commits
  1.0.0 subject rules, absolute no-co-authorship/no-AI-attribution rules,
  restricted/secrets path checks, added-line secret patterns, or 10 MiB file cap.
  Validation reuses `docs/research/tools/version_control_policy.py`
  (`validate_commits`/`validate_commit_range`).
- Push on remote divergence/ahead history, URL/remote mismatch, protected branch,
  or undesignated branch; stop and surface the issue.

## Failure, retry, and stop semantics

- **Transient network failures** (DNS/connect/timeout/RPC/5xx/429/TLS transport):
  bounded retries (`max_retries=3`, exponential backoff capped at 60 s per
  attempt; no unbounded loop). Exhausted transient failure records
  `status=error`, `stop_reason=transient_network_error` and resumes on a later
  30-minute cycle.
- **Stop conditions** set `halted=true` and require explicit `--action
  clear-block` after the issue is resolved:
  - `protected_branch` (attempted `main` — always rejected),
  - `policy_violation` (lists commit compliance violations),
  - `remote_divergence` / `remote_ahead` (never pull/rebase/force),
  - `branch_not_authorized` (e.g. undesignated `research/*` or other branch),
  - `remote_url_mismatch`, `remote_missing`, `remote_auth_failed`,
    `push_auth_failed`, `policy_hook_rejected`, and other non-transient failures
    where blind retry is unsafe.
- A halted state is latched: scheduled ticks perform no work/push while halted;
  `--action clear-block` clears the latch after manual resolution.
- Every real attempt records state atomically in the local state file; the
  read-only dashboard `GitSyncCollector` surfaces status/branch role/head/ahead/
  halted/error/overdue and raises validated alert kinds
  (`git_sync_blocked`/`git_sync_error`/`git_sync_unavailable`/`git_sync_stale`).
  No recurring model inference is involved.

## Existing scheduling (no new task/daemon)

Existing Windows Task Scheduler task `\Mitsake-Research-Persistence` already runs
`docs/research/persistence/scheduled_tick.cmd` every minute. That wrapper calls
`git_sync.py --action sync --min-interval-seconds 1800` after the existing
supervisor tick/operations report. The script enforces:

- **30-minute cadence**: state `last_attempt_at_ms` throttling to
  `min_interval_seconds` (1800 s); non-due calls exit immediately (`skipped_throttled`).
- **Overlap lock**: `%LOCALAPPDATA%\Mitsake\git_sync\sync.lock`; stale lock 900 s.
- **Local logs**: wrapper output goes to
  `%LOCALAPPDATA%\Mitsake\git_sync\scheduler.log`, not into the repository.

No new scheduled task, plugin, dependency, background daemon, or model call is
added. Pause/disable the existing task or remove the git-sync line to suspend
automatic synchronization; existing supervisor pause/stop controls remain intact.

## Operations

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
$sync = 'C:\GitHub\scrabble\docs\research\workflow\git_sync.py'

# status (local state; no network):
& $py $sync --action status

# safe dry-run: validates branch/unpushed commits, writes no state/push
& $py $sync --action sync --dry-run --force

# manual immediate sync (respects protected-main/allowlist/validation/fast-forward rules)
& $py $sync --action sync --force

# after resolving a halted condition (divergence/policy/auth/hook), clear latch:
& $py $sync --action clear-block
# then run a fresh dry-run/sync to confirm resolution

# inspect local state/log outside repo:
Get-Content "$env:LOCALAPPDATA\Mitsake\git_sync\state.json"
Get-Content "$env:LOCALAPPDATA\Mitsake\git_sync\scheduler.log" -Tail 30
```

Exit codes: `0` success/no-op/skipped; `1` blocked/error on an actual attempt.
Worktree/index dirtiness is ignored for push decisions (only existing commits are
pushed), and the sync code never alters that dirtiness.
