# Version Control Policy

This repository follows a disciplined, accountable Git workflow. The policy applies to the
main development agent, the harness agent, subagents, automated workflows, and future
sessions. It is a repository-level requirement and is also summarized in [`AGENTS.md`](../../../AGENTS.md).

## 1. Conventional Commits and pull request titles

All new commits and pull request titles MUST conform to
[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

```text
<type>(<optional scope>): <description>
```

Required properties:

- Lowercase type and lowercase scope.
- Concise, imperative, technically meaningful description.
- Approved types: `feat`, `fix`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`,
  `chore`, `style`, `revert`, and the repository-specific type `research`.
- Prefer established subsystem scopes such as `engine`, `movegen`, `search`, `endgame`,
  `evaluation`, `belief`, `sampling`, `native`, `rules`, `clock`, `benchmark`, `training`,
  `research`, `harness`, `supervisor`, `dashboard`, `provenance`, `verification`, and
  `skills`.
- Use `!` and/or a `BREAKING CHANGE:` footer only for genuine incompatibilities. Do not
  introduce breaking changes casually.
- Include a substantive body and footers when the change needs explanation, verification
  evidence, limitations, or references to research/remediation identifiers.

`research` records research-specific changes or evidence that do not fit another type. It
must not obscure actual features, bug fixes, or performance changes.

Historical commits are not rewritten to fit this policy. The policy applies prospectively.

## 2. Authorship and prohibited attribution

No agent, AI model, AI provider, assistant, bot, or other automated tool may be added as a
co-author or attributed in any repository artifact created by an agent.

- **All `Co-authored-by:` trailers are prohibited without exception**, including
  case/format/spacing variations, aliases, email variants, and bot identities.
- Do not add AI/model/provider/assistant attribution through commit bodies, footers,
  pull request titles or descriptions, squash/merge/revert messages, `Signed-off-by:`,
  `Reviewed-by:`, `Generated-by:`, `Assisted-by:`, acknowledgments, contributor lists,
  automated signatures, or branding statements.
- Use only the existing legitimately configured Git author and committer identity. Do not
  fabricate or change identities.
- Inspect tool-generated commit and pull request text before submission. If an integration
  inserts prohibited attribution, disable that behavior through supported configuration or
  use a workflow that does not insert it.
- Never use `--no-verify` or another mechanism to bypass repository hooks or policy checks.

## 3. Commit boundaries and atomicity

Commit at coherent, verified boundaries rather than accumulating unrelated work:

- A confirmed bug correction and its regression tests.
- A completed algorithmic mechanism.
- A verified performance improvement.
- A foundational invariant and its regression tests.
- A completed research diagnostic or experiment closeout.
- A coherent documentation update or remediation milestone.

Each commit has one primary purpose. Do not combine unrelated engine changes,
infrastructure changes, research evidence, formatting churn, and documentation updates in
one oversized commit. A reviewer must be able to understand, evaluate, and revert the change
without affecting unrelated work.

## 4. Inspection, explicit staging, and verification

Before every commit:

1. Inspect the branch and worktree status.
2. Identify cycle-owned changes and preserve unrelated work.
3. Review the relevant diff.
4. Run the route-required verification for the change
   (see [`CONSTRAINTS.md`](../../../CONSTRAINTS.md)).
5. Stage only explicit intended files or hunks; never use `git add -A` or `git add .` in a
   shared/concurrently modified repository.
6. Review the staged diff.
7. Run `docs/research/tools/version_control_policy.py validate-staged` (the pre-commit hook
   runs it automatically).
8. Validate the commit message with the commit-msg hook or directly with
   `docs/research/tools/version_control_policy.py validate-commit-msg`.
9. Confirm no prohibited attribution or sensitive/restricted content is present.
10. Create the commit and verify the resulting commit and remaining worktree status.

The tracked hooks in `.githooks/` enforce the message and staged-content checks when the
repository-local `core.hooksPath` points at `.githooks`. The local setup also preserves the
existing Git LFS hooks.

## 5. Concurrent work and repository history

- Keep ownership of concurrent changes clearly separated. Use isolated branches/worktrees
  where appropriate, without switching branches in a worktree actively used by another
  agent or experiment.
- Do not interrupt active experiments, invalidate sessions, discard uncommitted work, or
  modify shared configuration without coordination.
- Force-pushing, rewriting shared history, amending, rebasing another agent's work,
  destructive resets, destructive worktree cleanup, deleting branches containing
  unintegrated work, and bypassing branch protection or required verification are prohibited
  unless separately and explicitly authorized.
- Preserve legitimate historical authorship and research evidence. Use ordinary forward
  commits and explicit reverts for corrections.

## 6. Pull requests

When remote operations are authorized:

- PR titles use the Conventional Commits subject syntax and contain no prohibited
  attribution.
- PR descriptions use the applicable sections: Summary, Problem, Implementation,
  Correctness and verification, Research evidence, Performance and resource impact, Risks
  and limitations, Rollback, and References.
- Keep PRs proportionate to scope. Small documentation fixes do not need elaborate reports.
- Clearly distinguish exploratory results from validated competitive evidence; never invent
  measurements or claim independent verification performed only by the implementer.

Standing owner authorization (corrected 2026-12-26) permits **unattended Git
synchronization** only through `docs/research/workflow/git_sync.py` on the
existing authorized remote (`origin` =
`https://github.com/akhaled247/mitsake.git`). `main` is the **protected
integration branch**; automatic synchronization must **NEVER push directly to
`main`**, even if its commits are compliant. `develop` is the primary continuous
engine-development branch, `harness/*` are designated harness branches,
`neural-reset` is the explicitly designated active neural-reset research branch,
and `research/*` branches are allowed only when explicitly listed in
`explicit_research_branches` in `git_sync_policy.json`. Routine engine
development occurs on `develop` or a designated branch. Integration into `main`
occurs only through reviewed pull requests and explicit owner approval. The sync
tool pushes only existing, policy-compliant fast-forward commits when unpushed
changes exist; it never stages, commits, pulls, merges, rebases, force-pushes,
bypasses hooks, or modifies repository contents, and stops (latching blocked
state) on remote divergence, protected-branch targeting, or policy violations.
Policy, bounded retries, scheduling (existing persistence task throttled to 30
minutes), state, and dashboard reporting are in
[`GIT_SYNC_POLICY.md`](GIT_SYNC_POLICY.md). The owner retains control over
merging into `main`.

Manual pushes, opening PRs, merging, or publishing releases remain subject to the
authorization required by repository rules and the active task. Never force-push
or rewrite shared history.

## 7. Research provenance and recovery points

Every consequential experiment must be traceable to the exact implementation and
configuration that produced its results. Record the Git commit SHA, relevant worktree
modifications, native binary identity, resolved configuration, lexicon/asset fingerprints,
experiment identifier, seed namespace, dataset identity, opponent configuration, and
verification status as applicable.

Prefer official confirmatory experiments against committed, reproducible source states. If a
protocol permits a modified worktree, capture the complete relevant diff. Never represent a
dirty worktree as identical to Git HEAD, and do not modify files used by an active
experiment in a way that compromises reproducibility.

At meaningful milestones, record commit identifiers in checkpoints and research records so
that an interrupted session can determine the last verified state, current branch,
outstanding changes, active experiments, pending verification, unintegrated commits, and
pending pull requests without relying on conversational memory.

## 8. Sensitive and restricted assets

Inspect staged content before committing or pushing for API keys, authentication tokens,
credentials, private configuration, machine-specific secrets, restricted lexicon assets,
proprietary datasets, unauthorized third-party content, unnecessary binaries, temporary
caches, and large generated artifacts that are not required for reproducibility. Respect
NWL23 and other restricted-asset rules; never transfer restricted material to external
services. Use existing artifact-retention policies rather than committing everything.

## 9. Deterministic enforcement

The standard-library validator
[`docs/research/tools/version_control_policy.py`](../tools/version_control_policy.py)
implements:

- Conventional Commits syntax, approved types, and lowercase scopes.
- Case/format-insensitive prohibited co-authorship and AI attribution detection.
- Pull request title validation.
- Staged-content checks for common secret/credential patterns, restricted asset paths,
  and oversized files.
- Existing-commit range validation (`validate-commits`/`validate-commit-range`) for
  push synchronization: commit messages, attribution, restricted paths, secret patterns,
  and file-size limits on every unpushed commit.

Its regression tests live in
[`docs/research/tools/tests/test_version_control_policy.py`](../tools/tests/test_version_control_policy.py)
and cover positive and negative fixtures. The validator must not be bypassed with
`--no-verify`.

## 10. Audit and compliance report

See [`VERSION_CONTROL_AUDIT.md`](VERSION_CONTROL_AUDIT.md) for the initial audit, local hook
arrangement, verification evidence, and remaining authorization or repository-side risks.
