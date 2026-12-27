# Unattended Git synchronization policy

Status: active owner authorization (2026-12-26). Reference implementation:
[`git_sync.py`](git_sync.py), machine policy
[`git_sync_policy.json`](git_sync_policy.json), scheduling wrapper
[`../persistence/scheduled_tick.cmd`](../persistence/scheduled_tick.cmd).

## Authorization and scope

The repository owner explicitly authorized unattended Git pushes to the
**existing authorized GitHub remote** for **designated development and harness
branches**:

- Remote: `origin` = `https://github.com/akhaled247/mitsake.git`.
- Designated development branch: `main`.
- Designated harness branches: `harness/*`.
- Other branches are refused (`branch_not_authorized`) and surfaced on the
  dashboard; changing designated branches requires an explicit policy edit/commit.
- The owner **retains control over merging into main**. Synchronization never
  merges, pulls, rebases, or publishes another branch into `main`; it only
  fast-forwards the currently checked-out designated branch by pushing existing
  commits that are already local and ahead of the remote.

## What synchronization may and may not do

May:

1. Read repository state (current branch, local HEAD, remote configuration,
   changed paths/commit metadata) with `git` read-only commands.
2. Query the remote branch head with `git ls-remote` (no fetch).
3. Fast-forward push **existing, already-committed** commits on the current
   designated branch using a plain non-force
   `git push --porcelain --no-recurse-submodules origin refs/heads/<branch>:refs/heads/<branch>`
   (normal hooks, including pre-push, run; never `--no-verify`).
4. Write local operational state/log outside the repository
   (`%LOCALAPPDATA%\Mitsake\git_sync\`, override `MITSAKE_GIT_SYNC_STATE_DIR`).

Must **not**:

- `git add`/stage, commit, amend, tag, pull, fetch, merge, rebase, reset,
  clean, checkout/switch branches, create/delete branches, or modify any
  working-tree/index/repository content.
- Force-push, use `+` refspecs, prune, push tags/other branches, bypass hooks, or
  rewrite history.
- Push when any unpushed commit fails policy validation: Conventional Commits
  1.0.0 message rules, absolute no-co-authorship/no-AI-attribution rules,
  restricted/secrets path checks, added-line secret patterns, or 10 MiB file cap.
  Validation reuses `docs/research/tools/version_control_policy.py`
  (`validate_commits`/`validate_commit_range`).
- Push on remote divergence/ahead history, URL/remote mismatch, or unauthorized
  branch; stop and surface the issue.

## Failure, retry, and stop semantics

- **Transient network failures** (DNS/connect/timeout/RPC/5xx/429/TLS transport):
  bounded retries (`max_retries=3`, exponential backoff capped at 60 s per
  attempt; no unbounded loop). Exhausted transient failure records
  `status=error`, `stop_reason=transient_network_error` and resumes on a later
  30-minute cycle.
- **Stop conditions** set `halted=true` and require explicit `--action
  clear-block` after the issue is resolved:
  - `policy_violation` (any commit policy error — lists violations),
  - `remote_divergence` / `remote_ahead` (never pull/rebase/force),
  - `branch_not_authorized`, `remote_url_mismatch`, `remote_missing`,
  - `remote_auth_failed`, `push_auth_failed`, `policy_hook_rejected`,
  - other non-transient remote/push failures where retrying blindly is unsafe.
- A halted state is latched: the 30-minute schedule performs no work/push while
  halted; `--action clear-block` clears the latch after manual resolution.
- Every real attempt records state atomically in the local state file; the
  read-only dashboard `GitSyncCollector` surfaces status/head/ahead/error and
  raises `git_sync_blocked`/`git_sync_error`/`git_sync_unavailable`/`git_sync_stale`
  alerts. No recurring model inference is involved.

## Existing scheduling (no new task/daemon)

Existing Windows Task Scheduler task `\Mitsake-Research-Persistence` already runs
`docs/research/persistence/scheduled_tick.cmd` every minute. That wrapper now
calls `git_sync.py --action sync --min-interval-seconds 1800` in addition to the
existing supervisor tick/operations report. The script enforces:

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

# safe dry-run: validates unpushed commits and prints would-push intent; writes no state/push
& $py $sync --action sync --dry-run --force

# manual immediate sync (respects policy/validation/fast-forward rules)
& $py $sync --action sync --force

# after resolving a halted condition (divergence/policy/auth/hook), clear latch:
& $py $sync --action clear-block
# then run a fresh sync/dry-run to confirm the resolution

# inspect archive/logs outside repo:
Get-Content "$env:LOCALAPPDATA\Mitsake\git_sync\state.json"
Get-Content "$env:LOCALAPPDATA\Mitsake\git_sync\scheduler.log" -Tail 30
```

Exit codes: `0` success/no-op/skipped; `1` blocked/error on an actual attempt.
Worktree/index dirtiness is ignored for push decisions (only existing commits are
pushed), and the sync code never alters that dirtiness.
