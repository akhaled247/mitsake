# M1075: pinned Macondo LEVEL5_PROBABILISTIC feasibility pair

**Status:** prospective, one fresh seat-swapped cluster; feasibility only. SIMMING remains held pending recoverable exact-endgame proof provenance.

## Question and frozen policy

Can the installed Macondo v0.13.9 `LEVEL5_PROBABILISTIC` policy serve as a distinct, operational local opponent through ordinary and bag-empty turns while Mitsake's current champion completes a replayable equal-clock seat-swapped pair? This pair checks routing, legal action, turn traces, and clock accounting only. Two games do not support a strength claim or adoption decision.

The seedless helper preflight is `M1075_level5_seedless_preflight.json`; it must remain PASS and hash-pinned. It probes archived public views from ordinary, one-tile-bag, and bag-empty turns, requiring one helper metric and a legal move. Match games use pinned Macondo v0.13.9 `LEVEL5_PROBABILISTIC` / `macondo-level5-prob`, local NWL23 and WESPA rules, installed M1074 native champion defaults (Rust depth 1, equity pool, 6 roots × 4 trials, 1200 ms rollout cap, max-score reply, legacy utility, exact threshold 6), and one worker.

## Clock, trace, and stop rules

Each actor receives 60,000 ms cumulative charged `choose()` wall per game. Charge helper process startup, IPC, and parsing to Macondo; retain helper-internal BestPlay duration separately. At or above remaining time, the selected move is not applied and the actor forfeits. Never substitute helper internal time for charged wall. A helper/telemetry error or incomplete exact result stops invocation as an integrity/operational failure; do not convert it to a pass. Persist each turn before continuing and each completed game before starting the next. Acting Mitsake legal public views and all actions are replayed; no hidden rack, future state, or bag order may be written. Both game indices (search seat 0 and 1) must complete or be explicitly adjudicated, both actors' clock totals must reconcile, and every applied action must be legal. Any failure leaves the seed row `INVOKED_RETIRED`; no retry or replacement.

## Fresh block and lifecycle

After the seedless preflight and source freeze pass, reserve seed **20301615** for one seat-swapped cluster (two games, champion vs LEVEL5_PROBABILISTIC). Mark it `INVOKED_RETIRED` immediately before game one. Mark it `CONSUMED` only after both game records, complete legal turn traces, bilateral clock reconciliation, and the feasibility summary are durably written. Preserve the already retired M1072–M1074 blocks and M1038's `RESERVED_NOT_INVOKED` status. Do not expand to a larger panel based on this pair alone.

## Invocation

From `mitsake/`, run `python.exe scripts/m1075_level5_feasibility_pair.py --pilot`, verify the resulting source freeze, then run `python.exe scripts/m1075_level5_feasibility_pair.py`. No runner, source, policy, or criteria edits after invocation.
