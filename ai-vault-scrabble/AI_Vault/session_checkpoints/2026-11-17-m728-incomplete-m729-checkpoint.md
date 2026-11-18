# 2026-11-17 checkpoint: M728 incomplete; M729 reply-policy reproduction preregistered

## M728 disposition

- Tier 1, Tier 2, source freeze, and seed reservation passed before collection.
- HASTY max-score control logged 28 games (20296758-20296785). During game 29, Macondo returned nonzero with empty captured stdout/stderr. No panel JSON exists. See `experiments/bench-external/M-728_macondo-hasty_max-score_20296758_30games.log`.
- The runner manifest remained `RUNNING` after process exit. It is recorded as `INCOMPLETE` now; the original cause is unresolved.
- Quarantine partial spreads; retire HASTY 20296758-20296787 and unused SIMMING 20296788-20296817. No retry, replacement, or inference.
- Full disposition: `experiments/M-728_disposition.md`.

## Infrastructure repair

Macondo failures now preserve exit code, command, cwd, and bounded output tails. The atomic supervisor is integrated into `scripts/research_panel_runner.py`; fake success/failure/timeout/stale-worker checks pass. The client, supervisor, runner, and tests are frozen in `experiments/M-728_failure_repair_freeze.json`. Focused verification: 22 tests passed; py_compile passed. Fake Python child processes only; no Macondo or seed data. See `experiments/M-728_failure_diagnostics_repair.md`.

## M729 routing

Two provisional selections were withdrawn before implementation: shared public-information MCTS repeats M688 (runtime failure); joint rack/policy belief repeats M697 (three warmed-runtime failures). The post-repair three-family slate selects an independent reproduction of M728's unanswered profile-conditioned reply-policy hypothesis. The same-family exception is recorded before implementation: M728 failed before any treatment arm and produced no usable panel JSON, so there are no algorithm results to tune. Preserve M728's arms, compute, opponent, thresholds, analysis code, and bootstrap seed; use fresh seeds only. The primary-family streak is Opponent action/reply = 2, so the next substantive experiment after M729 must use a different family.

Proposed seed ranges HASTY 20296818-20296847 and SIMMING 20296848-20296877 had no hits in the existing forbidden-seed file or searched reservation/manifest history. They remain **unreserved** until M729 implementation/Tier 2/source freeze pass.

## Next actions

1. Implement the one-shot M729 collector: each panel runs under `research_panel_runner.py`; outer manifest updates are atomic; child panel output is unbuffered; every arm has a separate state and log hash. Refuse resume/retry if any artifact exists.
2. Add a reconciliation path that inspects supervisor states and marks stale/dead workers interrupted without relaunching them.
3. Generate a new seed-free local fixture cohort (do not reuse M728 Tier 2 seeds) and run Tier 1/Tier 2.
4. Freeze source/runtime/binaries, reserve the proposed target ranges, and launch only once under the 7,200-second cap.

No production defaults, champion, ladder rung, or EX-182 changes.
