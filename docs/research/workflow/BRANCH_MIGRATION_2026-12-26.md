# Branch migration record (2026-12-26)

Status: **migration performed on this working tree; main integration remains
owner-controlled.**

## Preflight inspection (read-only)

- Active branch at start: `main` at `30732d74` (`fix(workflow): record updated
  remote head after synchronization push`).
- `origin/main` was also `30732d74`; **no unpushed commits** on `main`
  (`rev-list --left-right --count origin/main...HEAD` = 0/0).
- Existing local branches: `codex/m963-depth1-deadline` (`cf6cd80f`),
  `codex/m964-helper-deadline` (`cf6cd80f`), `m1108-proof-clock` (`7b41840a`);
  no `develop` branch existed; remote only had `refs/heads/main`.
- Detached worktrees existed at `C:/GitHub/scrabble-m1316-dev`,
  `C:/Temp/scrabble-m1419-dev`, `C:/Temp/scrabble-onebag-wdl`, and
  `C:/Users/abdul/AppData/Local/Temp/opencode/scrabble-baseline-80530a55`;
  they were left untouched.
- Uncommitted work in the shared checkout (main development agent): 36
  modified files + untracked artifacts (engine/native/foundation/evidence);
  index had no staged changes; all preserved byte-for-byte.
- Active work: main session `ACTIVE_RESEARCH`; `app_jobs=0`;
  `timing_sensitive=false`; no active experiments. Foundation tests were running
  in the main session and were not interrupted.

## Published main history (preserved; no history rewrite)

Development/harness commits up to and including `30732d74` — including earlier
harness commits `339893a4`, `06203889`, `30732d74`, `3d2220de`, `b02aa350`,
`774fe629`, `2d6775df`, `0de39eee` — had already been pushed to `origin/main`
under the prior authorization. They remain published history. Per policy, no
history rewrite, force-push, reset, or attempt to undo them was performed.
`main` now stays at `30732d74` (`origin/main` unchanged).

## Migration actions

1. Created local `develop` at `30732d74` and switched the shared checkout to
   `develop` (`git switch -c develop` from the same commit). No file content,
   index entry, untracked file, or history was changed or discarded; all dirty
   main-agent work moved with the checkout unchanged.
2. Applied the corrected sync policy on `develop` (commits `9f3e20db` and
   `b9312d89`): `main` protected and never auto-pushed; allowlist `develop`,
   `harness/*`, and exact `explicit_research_branches` entries for `research/*`.
3. Corrected sync dry-run validated only those two new commits and pushed them
   to a new `origin/develop` (`b9312d89`); `origin/main` remained `30732d74`.
   Observe `origin/main` is not updated by sync on `develop`.
4. Restarted dashboard (pid `39672`) verified live snapshot:
   `git_sync.branch=develop`, `branch_role=development`,
   `protected_branches=[main]`, `status=pushed`, local/remote `b9312d89`,
   `ahead=0`, collector healthy, zero git-sync alerts.
5. Added and queued non-interrupting main-session directive
   `docs/research/MAIN_SESSION_BRANCH_MIGRATION_DIRECTIVE.md` (message
   `msg_2b4e3cc4b001RMWMw81Mn56WMp`, HTTP 200/inbox visible); shared worktree
   is already on `develop` and the development agent continues there without
   session reset or model change.

## Verification evidence

- `docs/research/workflow/tests/test_git_sync.py`: **12 tests pass**, including
  `test_protected_main_rejected_even_when_commits_are_compliant` (validated
  commit would pass policy checks; sync returns
  `stop_reason=protected_branch`, `halted=true`, remote main unchanged),
  `test_explicit_research_branch_designation_required`, and
  `test_policy_rejects_allow_pattern_matching_protected_main`.
- Observability tests: **29 pass** (Git sync branch role/protected policy UI).
- Context hygiene check: **ok=true**.
- Harness evaluation: **71 tests, 13 checks, all_ok=true**.
- Live dry-run on `develop`: `dry_run_would_push` with only correction commits;
  live sync: `pushed` to `origin/develop`; remote heads verified
  `develop=b9312d89`, `main=30732d74`.

## Outstanding items / blockers

- Integration of `develop` into `main` requires a reviewed pull request and
  explicit owner approval; automatic merging/direct pushing to `main` is
  prohibited and not implemented.
- Previously published commits on remote `main` remain (no destructive unwind).
- Existing task scheduler runs under interactive logon; auth/network failures
  surface on dashboard as `git_sync_blocked`/`git_sync_error` and latch halted
  until resolved/cleared.
- Other local branch/worktree snapshots remain historical and were not modified.
