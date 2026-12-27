# Main-session branch migration directive (non-interrupting)

Target session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` ("24/7 Mitsake Development").
Queued message id: `msg_2b4e3cc4b001RMWMw81Mn56WMp` (HTTP 200, visible in
session inbox; non-interrupting).
Mechanism: OpenCode inbox `POST /api/session/<id>/synthetic` with
`resume:false` (non-interrupting; no reset/restart/model change).

## Directive text

Branch/workflow correction (non-interrupting; do not reset session or discard
work): shared checkout is now on `develop` at `30732d74`, created from protected
`main`; all uncommitted/untracked files were preserved unchanged. `main` is now
the protected integration branch; automatic Git sync NEVER pushes `main` and no
direct push or merge to `main` is authorized. Integration into `main` requires a
reviewed pull request and explicit owner approval. Continue routine engine
development on `develop` (harness branches `harness/*`; `research/*` only if
explicitly listed in `docs/research/workflow/git_sync_policy.json`). Corrected
sync policy/docs are committed on `develop` (`9f3e20db`, `b9312d89`) and
`origin/develop` is published; `origin/main` remains at `30732d74`. No history
rewrite/force-push/pull/merge occurred. Details:
`docs/research/workflow/BRANCH_MIGRATION_2026-12-26.md`.
