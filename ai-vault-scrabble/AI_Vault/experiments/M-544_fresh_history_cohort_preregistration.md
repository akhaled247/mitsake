# M544 preregistration: fresh public-history cohort

**Date:** 2026-11-13. **Class:** discovery data collection for history-aware inference; not a strength comparison.

## Purpose

Collect a new, unopened cohort of complete NWL23 public turn histories after M542 aborted. M543's five direct non-seed helper launches passed, so use the same M530-frozen cgo helper. M542 seeds are retired and excluded.

## Frozen procedure

- Reserve seeds 20269703-20269707, five games against Macondo v0.13.9 `SIMMING_BOT`, with Mitsake EX-182 configuration identical to M530: Rust engine, 3s deadline/cap, 750ms reserve, 8 trials, 12 candidates, depth2, exact threshold6, `equity_score_union`, legacy utility. Macondo uses 3s context, one thread, explicit NWL23 and same helper binary. Unique deterministic M544 master seed.
- Store panel JSON, complete turn JSONL with search rack, log and supervisor. One collection only, no retries/replacements/pooling. Hard cap 3600s. On any collector/helper failure, retire the full block and preserve partial artifacts.
- Freeze this preregistration, collector, exact panel and engine Python/Rust/native sources, helper, lexicon/runtime and current worktree signature. The runner must verify every frozen hash and only then invoke the collector in the same fail-fast process. If any freeze assertion fails, do not launch.

## Gate

Usable cohort requires five terminal games, zero truncations/helper failures, exact panel replay, and all expected turn records. This collection does not compare algorithms and cannot support a strength claim. A separate inference diagnostic must be preregistered after the collection audit; any states used here remain discovery data. Next unreserved seed after this block: 20269708.
