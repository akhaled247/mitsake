# Main-session harness tooling directive (queued 2026-12-26)

Target session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` ("24/7 Mitsake Development").
Queued message id: `msg_2b4937ec5001zg6BO99KzjhiGF` (queued
2026-12-26 16:58 local / 22:58 UTC).
Mechanism: OpenCode 2.6.7 inbox `POST /api/session/<id>/synthetic` with
`resume:false` (non-interrupting; no wake/restart/model/prompt change; no
active job touched).

## Concise directive text sent (860 chars)

Harness tooling update (non-interrupting; no action needed now). Read-only
shared helpers are available to cut full-file reads/parsing:
`docs/research/tools/research_evidence.py` with `related M#` (compact
evidence/artifacts/seeds/reliability/related cards), `ledger --experiment M#`
or `--seed N` (seed status without reading the 648KB ledger), `closed "topic"`
(prior closed routes), `search "query"`, and `status` (active-arm progress +
timing-sensitive advisory). `docs/research/tools/position_lab.py list/show`
accesses 59 verified public positions (43 exploratory / 16 heldout;
hidden-info allowlist; validation split currently empty). Docs:
`docs/research/harness/README.md`. No engine/source/gate/model changes; no
dependency/OS task; no routine reporting required. Use only when relevant;
avoid CPU-heavy work while a timing-sensitive panel is active.

## Delivery verification

HTTP 200 response; message queued in the session inbox (`resume:false`). Both
the earlier discovery directive (`msg_2b483b27b001O7Q9aJiUXEtcWx`) and this
tooling message are present in `session_inbox` (`steer`, sequence 11488/11489)
and will deliver at the next main-agent turn (the supervisor's
`EXECUTION_STATE.inbox_pending` field still showed 1 at audit time; the inbox
table has both rows). No experiment state or seed ledger was modified by this
operation.
