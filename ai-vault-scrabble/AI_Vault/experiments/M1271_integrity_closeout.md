# M1271 score-guard Macondo panel integrity stop

Date: 2026-12-21

Both registered 80-game arms completed on the shared 40-cluster block. The
independent outcome-excluding audits failed the preregistered strict 2,000 ms
decision clock limit in both arms. Raw had five over-limit decisions, all by
Macondo, with a maximum of 2,007.155 ms. Guarded had six, all by Macondo, with
a maximum of 2,006.271 ms. Each clock violation produced both a decision-level
and corresponding turn-level audit error. No other audit errors were reported.

No W/D/L, spread, paired outcome, or game-total clock comparison was opened or
computed. This panel has no strength inference. Seeds 20302787-20302826 remain
`INVOKED_RETIRED`; they cannot be reused. Both arm files, independent audits,
freeze manifests, launcher logs, and clock-only closeout JSON are preserved in
this directory. See `M1271_integrity_closeout.json` for clock-only per-arm
provenance and input hashes.

The stop is an actual elapsed-time issue, not the earlier smoke-audit field
mapping: the strict 2,000 ms audit found 11 Macondo decisions 0.1-7.155 ms over
the limit. Any future panel must register a common elapsed-time tolerance
before invocation while preserving both engines' 2,000 ms requested decision
budgets and reporting measured game-total thinking time.
