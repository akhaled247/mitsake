# Version Control Policy Audit

Date: 2026-12-26
Repository: `C:\GitHub\scrabble` (`akhaled247/mitsake`)
Scope: initial audit for the mandatory Conventional Commits, authorship, and workflow policy.

## Current branch and worktree arrangement

- Active checkout: `main` at `53792b2e` tracking `origin/main`.
- Additional registered worktrees exist at `C:/GitHub/scrabble-m1316-dev`,
  `C:/Temp/scrabble-m1419-dev`, `C:/Temp/scrabble-onebag-wdl`, and
  `C:/Users/abdul/AppData/Local/Temp/opencode/scrabble-baseline-80530a55`. They are detached
  or historical analysis checkouts; this audit did not modify, switch, or remove them.
- No branch switch, rebase, amend, reset, or worktree cleanup was performed.

## Existing uncommitted changes and ownership

The main worktree contained pre-existing changes before this policy update. They are preserved
and excluded from the policy commit:

- Foundational remediation engine edits in `mitsake/scrabble_engine/` and
  `mitsake/scrabble_native/src/` (public-information canonicalization, transactional state,
  exact-search error propagation, KLV2 semantics, tile invariants) plus
  `mitsake/tests/test_klv2_reader.py`.
- Research closeout and telemetry updates for `M1472` in `RESEARCH_LOG.md`,
  `ai-vault-scrabble/AI_Vault/`, `docs/research/`, and `observability/runtime/`.
- Existing/untracked research tooling, humanities directives, position-lab, harness, and
  skill additions.

These belong to the ongoing autonomous research/foundational workstream. The policy change
only stages its own files explicitly; unrelated dirty-worktree content is untouched.

## Existing commit-message conventions

- Historical commits use a mix of Conventional-Commits-like subjects
  (`fix(macondo): ...`, `research: ...`) and free-form subjects
  (`Record M1443 spatial proposal terminal screen`, `122626 451pm`, `Add ...`).
- The immediately preceding commits are noncompliant with the new policy; historical
  commits are preserved as-is and not rewritten, per policy.
- Recent commit bodies/trailers were inspected and contained no prohibited co-authorship or
  AI attribution.

## Existing hooks, CI, and attribution behavior

- Existing `.git/hooks/` contains Git LFS hooks only: `pre-push`, `post-commit`,
  `post-checkout`, and `post-merge`. There was no `commit-msg` or `pre-commit` hook.
- No repository `.github/workflows` CI configuration exists at the project root. Workflow
  files under `.tools/` belong to a vendored tool checkout, not this repository's CI.
- Local Git configuration has no `commit.template` and no prior `core.hooksPath`.
- Configured author identity is the existing `akhaled247 <abdullahkhaled0224@gmail.com>`;
  no identity setting was changed.
- No automatic attribution injection was detected in local configuration or recent commit
  objects. Tool-generated messages must still be inspected before commit because some
  integrations can insert prohibited trailers; the commit-msg hook will reject them.

## Implemented policy changes

- Added [`VERSION_CONTROL_POLICY.md`](VERSION_CONTROL_POLICY.md): Conventional Commits
  1.0.0 format, approved types including `research`, lowercase scopes, explicit staging,
  atomic verified commits, provenance, sensitive-content rules, no co-authorship/AI
  attribution, history protections, and PR description structure.
- Updated root [`AGENTS.md`](../../../AGENTS.md), [`mitsake/AGENTS.md`](../../../mitsake/AGENTS.md),
  and [`ai-vault-scrabble/AGENTS.md`](../../../ai-vault-scrabble/AGENTS.md) to make the policy
  authoritative and durable across sessions and subagents.
- Added standard-library validator
  [`docs/research/tools/version_control_policy.py`](../tools/version_control_policy.py) with:
  - `validate-commit-msg`: Conventional Commits syntax, approved types, lowercase scopes,
    and case/format-insensitive co-authorship and AI-attribution rejection.
  - `validate-pr-title`: same subject and attribution checks for PR titles.
  - `validate-staged`: staged path checks for `.env`/key/credential files and restricted
    lexicon assets, oversized staged files (`>10 MiB`), and added-line checks for private-key
    headers and common token/credential patterns without echoing secret values.
- Added `.githooks/commit-msg` and `.githooks/pre-commit`, plus copies of the existing Git LFS
  `post-commit`, `post-checkout`, `post-merge`, and `pre-push` hooks so switching to the
  tracked hooks path preserves LFS behavior.
- Added positive/negative regression tests in
  [`docs/research/tools/tests/test_version_control_policy.py`](../tools/tests/test_version_control_policy.py).

## Verification

- `mitsake/.venv/Scripts/python.exe -m unittest discover -s docs/research/tools/tests -p "test_version_control_policy.py" -v`
  passed 9/9 tests, covering valid/invalid Conventional Commits, approved/unknown types,
  uppercase scopes, malformed subjects, PR titles, co-authorship format/case variants,
  prohibited AI attribution trailers/phrases, restricted staged paths, secret patterns,
  generic credential assignments, and safe staged content.
- The repository-local `core.hooksPath` is set to `.githooks`; both hooks were exercised
  with compliant/invalid fixtures and the actual policy commit was validated by both hooks.
- No secret/restricted asset from the policy files was staged or committed.

## Remaining authorization requirements and risks

- No push, pull request, merge, release, or remote branch operation was performed. Those
  require separate explicit authorization.
- Server-side branch protection and CI enforcement for remote pull requests cannot be
  configured from this local checkout without authorization; the tracked validator and hooks
  provide local deterministic enforcement.
- Historical commits remain noncompliant and are intentionally not rewritten.
- The main worktree remains dirty with the unrelated ongoing research/foundational changes
  documented above; those must be committed separately at their own verified boundaries.
- Hook installation depends on the repository-local `core.hooksPath` setting; a fresh clone
  must configure that local setting (while preserving LFS hooks) to activate the tracked
  hooks. The validator remains directly runnable without hooks.
