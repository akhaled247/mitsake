# M-1041 — cooperative inner-movegen deadline work/clock diagnostic

**Registered 2026-12-13 before invocation.** Local-only; no games, Macondo, official seeds, default changes, or M-1038 invocation. M-1039 remains **DIAGNOSTIC_GATE_FAILED** and M-1040 remains **INTERRUPTED_NO_INFERENCE**; this fresh diagnostic changes neither result.

## Arms and clocks

Common search: 12 roots × 64 trials, depth 2, equity-score union, score reply, spread, legacy utility/transition, uniform allocator, parallel inner movegen, one root worker. Shuffle the three arm orders for each of four paired replicates per position with `Random(10402039)`; paired arms share search seed `fixture_seed ^ (0x10410000 + replicate_index)`.

- **C1200:** no cooperative cancellation, 1200 ms cap.
- **T1200:** cooperative cancellation, 1200 ms cap. The existing deadline reserves 15 ms, so inner movegen cutoff is 1185 ms.
- **C1185:** no cooperative cancellation, 1185 ms cap, matching T1200's inner cutoff. The shorter outer cap is explicit; report wall and overrun against each configured cap.

Warm each arm once per position; exclude warmups from all comparisons.

## Fresh fixtures

Seeds **10402007** early (4 greedy plies), **10402017** mid (10 plies), **10402027** late (greedy to bag 7–14, maximum 100 plies). Missed phase fixtures retire without replacement. These are local fixture seeds, not official match seeds. M-1040 smoke seeds and interrupted M-1040 formal fixtures are retired and not reused.

## Measures and fixed interpretation

Record public position digest, bag count, per-arm root-support vector length, work ceiling (`support × 64`), candidate visits, scheduled and completed full trials, fallback count, interruption flags, legal selected action/digest, wall, configured cap, and cap overrun. Integrity requires same nonzero support across all arms for a fixture, ceiling exactly support × 64, selected actions legal, `full_trials + fallback <= scheduled_visits <= ceiling`, and four complete paired replicates per fixture. Rust tests must show parallel-worker TLS cancellation, no-deadline parity, and interrupted-trial rejection. T1200 wall must be ≤1320 ms on every measured repetition.

Report the paired T1200−C1185 full-trial deltas by phase and T1200−C1200 wall/work differences; no strength or champion claim. Clock-path KEEP is allowed only if all integrity gates pass and T1200 meets its wall bound. Work loss relative to C1200 is disclosed; it is not a separate rejection criterion because this arm reserves 15 ms for completing the decision after the matched inner cutoff. Any gate failure means scoped revert of M-1039-owned source hunks.

## Durable lifecycle

Runner `mitsake/scripts/m1041_parallel_deadline_work_clock_screen.py` appends and flushes each completed warmup/arm row to `M-1041_progress.jsonl` before proceeding. Final profile is written only after all positions and repeats complete. If interrupted, preserve progress, mark all invoked local fixture IDs retired, make no inference, and do not resume or reuse them; register a new fresh cohort and route before another invocation.
