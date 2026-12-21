# M-1043 — amortized cooperative deadline checks

**Registered 2026-12-13 before implementation/profile.** Local-only; no games, Macondo, official seeds, default changes, or M-1038 invocation. M-1039's diagnostic gate remains failed. M-1042 established correct cap origin and passed integrity/clock gates, while T1200 completed 4–14% fewer full trials than the equal-effective C1185 arm. Source audit found `Instant::now()` on each recursive GADDAG node. M-1043 tests reducing that clock-check cost.

## Change

Under an active cooperative deadline, poll the absolute `Instant` every **64** recursive movegen visits, checking immediately on the first visit. Preserve immediate propagation of an already-recorded interrupted flag. Test-only deterministic visit-budget cancellation remains checked on every visit. With no active deadline, traversal results and normal exhaustive APIs remain unchanged. Worker TLS still inherits the absolute deadline; interrupted generations remain incomplete and cannot become passes or folded utilities.

## Disjoint smoke and fresh fixtures

Pre-profile disjoint smoke: seeds **10404007** early (4 greedy plies), **10404017** mid (10 plies), **10404027** late (bag 7–14, max 100). Verify actual support vectors match between arms and `support × 64` equals the maximum work ceiling. Retire these smoke IDs after invocation; they do not enter the formal profile.

Formal fresh fixtures: **10405007/17/27**, same early/mid/late rules. No replacement for a phase miss. Four paired timed repeats/position; arm order shuffled by fixed `Random(10405039)`; paired RNG `fixture_seed ^ (0x10430000 + replicate_index)`. Warm each arm once/position outside timed repeats. Arms are **C1185** (cooperative off, 1185 ms cap) and **T1200** (cooperative on, 1200 ms cap with 15 ms reserve, effective inner cutoff 1185 ms). Both use the depth-2 `started` origin, `include_root_gen_in_cap=false`, 12 candidates × 64 trials, and the M-1042 configuration.

Run one no-deadline parity pair/fixture at 3,600,000 ms (cooperative off/on) with common seed. Require identical support and root IDs, exactly `support × 64` full trials each, same selected action, and no cap/deadline interruptions.

## Measures and gates

Record position digest, root IDs/support, work ceiling, per-root visits, scheduled/full/fallback trials, legal action/digest, wall and cap overrun, interruptions, root generation wall, and cap-meter elapsed. Integrity gates: same nonzero support/root IDs across C1185/T1200; ceiling exact; `full + fallback <= scheduled <= ceiling`; actions legal; no-deadline parity passes; treatment interrupts at least once over the bounded cohort; and T1200 wall ≤1320 ms on every repeat. Work-cost KEEP gate: mean paired T1200 full trials are at least **98%** of C1185 in each phase. This is a bounded local engineering diagnostic, not a strength claim or champion-adoption test. Any gate failure means revert only the M-1043 polling-cadence hunk and retain the verified M-1042 clock-origin implementation with its disclosed work cost.

## Lifecycle

Runner appends and flushes each arm to `M-1043_progress.jsonl`; final profile follows all runs. On interruption, preserve progress, retire all invoked local fixture IDs, make no inference, and register fresh IDs before another run. M-1038 remains held.
