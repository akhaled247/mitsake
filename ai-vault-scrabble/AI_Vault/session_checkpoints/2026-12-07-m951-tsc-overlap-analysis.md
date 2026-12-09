---
title: M951 frozen TSC replay overlap / scaling diagnostic
audience: agent
agent_load: default
date: 2026-12-07
---

# M951 TSC replay: category overlap vs parent enclosure

**ATTRIBUTION_NO_GO remains.** Frozen replay was not rerun. Analysis only: `2026-12-07-m951-tsc-replay.json` / `.py` vs current `mitsake/scrabble_native/src/movegen.rs`. No engine/TASK/RESEARCH_LOG edit; no new harness; no test/benchmark/game/seed.

## Independent numeric check (JSON calls)

Recomputed from the stored 1,600 `calls` rows. All of these match the published summary exactly.

| Quantity | Independent | Published |
| --- | ---: | ---: |
| `walk_elapsed_ticks` sum | 14,665,728,693 | same |
| exclusive scaled sum (= engine `walk_split_scaled_sum_ticks`) | 31,046,535,504 | same |
| exclusive / walk | **2.116944623339351** | same |
| per-call `exclusive_scaled_ticks` vs engine scaled sum | 0 mismatches | — |
| per-call `scale_sampled_ns(sampled_ticks, sampled_ops, total_ops)` integer identity | 0 mismatches | — |
| overshoot/residual identity vs max(0, exclusive−walk) | 0 mismatches | — |
| stratified bootstrap 5000, LCG seed **20261207**, 640 pos×phase cells (size 2 or 3) | ratio 95% CI **[2.040243469, 2.198265266]** | same |
| position-block bootstrap seed **20261208** | **[1.780321741, 2.295698663]** | same |

Bootstrap inputs: 20×32=**640** cells; every cell has 2 or 3 calls (80=2×32+16). Point ratio is the cohort sum ratio, not the mean of bootstrap replicates (replicate mean 2.117900).

## Sampling / scaling math

- Period **32**; phase = call-global index mod 32 (`deviations=0`). Each category has its **own** op counter; sample iff `op_index % 32 == phase` (`walk_split_should_sample`).
- Cohort ops / sampled ≈ 32: occupied 11,226,400 / 350,841 = **31.9985**; empty 53,364,000 / 1,667,624 = **32.0000**; terminal 65,017,200 / 2,031,789 = **32.0000**. Per-call sample fraction mean **0.031252**, pstdev **0.000254**. No empty sampled-ops-zero calls.
- Engine scaled ticks = `(sampled_ticks * total_ops) / sampled_ops` (integer). Pooled `(sum sampled_ticks / sum sampled_ops) * sum total_ops` is 31,046,786,635 vs engine 31,046,535,504 (truncation only). **`sampled_ticks * 32` already overshoots the parent by the same ~2.12×.** Wrong period or integer scale is not the 2.117×.

## Do the three categories overlap?

JSON has no per-interval timestamps, so overlap is from **call/timer boundaries in `walk`**, not from a second clock trace.

Order at each node (`movegen.rs` `walk`, ~5281–5434):

1. **Terminal** (`walk_split_terminal_begin` → optional `record(placed)` → `walk_split_terminal_end`) runs first when `index>0 || !placed.is_empty()`. TSC mode does **not** subtract nested Instant dedup/score (`nested_profile_timing_enabled` is false when `PROFILE_SPLIT_CLOCK_TSC`). The bucket is the full callback window, still **before** occupied/empty on this node.
2. **Occupied lookup** wraps only `cell_letter` + `trie.child` on nonempty cells; recursive `walk` is **outside** that mark.
3. **Empty** `PauseTimer` starts after terminal. `pause()` then recursive `walk`, then `resume()`. Nested occupied/terminal/empty therefore sit in the paused gap, not in empty `acc`. Extra `pause`/`resume` pairs increment `empty_cell_process_sampled_segments` (cohort **3,603,965** segments / **1,667,624** sampled empty ops = **2.161** segments/op).

Occupied vs empty are mutually exclusive on the same node (`cell != 0` vs empty). Terminal vs empty/occupied on the same node are sequential, not nested.

**Measured intervals are exclusive if `PauseTimer.pause` runs.** Data support that pause **does** run: mean sampled ticks/op are **occupied 139.5, empty 286.3, terminal 218.4** (~40–80 ns at ~3.5 GHz). If empty included nested walks, empty ticks/op would be millions, not hundreds. Category double-counting of nested work is **not** the 2.117×.

## Why exclusive/walk is 2.117× even with zero-reject positions

Two additive pieces (exact from the same sums):

| Slice | n calls | walk ticks | exclusive ticks | ratio |
| --- | ---: | ---: | ---: | ---: |
| All | 1600 | 14,665,728,693 | 31,046,535,504 | **2.116945** |
| `walk_elapsed_ticks==0` | **190** | 0 | **9,372,730,570** | (infinite per call) |
| Nonzero parent | 1410 | 14,665,728,693 | 21,673,804,934 | **1.477854** |
| `tsc_migration_rejected_intervals==0` | **1408** | 14,560,069,623 | 21,524,010,112 | **1.478290** |

`190/1600` parent zeros × their exclusive ticks / cohort walk = **0.63909**. **1.47785 + 0.63909 = 2.11694.** Every zero-tick call still has Instant `walk_elapsed_ns>0` (those 190 Instant-ns sum **1,951,835,100**). `zero_walk ∧ zero_reject` count is **0**: parent zero is the long-window `TSC_AUX` reject (`PROFILE_WALK_ELAPSED_TICKS=0` and reject++).

**Zero-reject positions still overshoot.** Position **11** (seed 20298102): **0** rejects, **0** zero-walk, **80/80** overshoot, exclusive/walk **1.759478**. Cohort zero-reject ratio **1.478**. Trustworthy ticks **41/1600**, all inside the 1408 zero-reject calls.

That leftover **~1.48× (1.76× on pos 11)** is **not** identified as category overlap. It is the expected bias of **`scaled = 32 × (true_sampled_work + RDTSCP/LFENCE pair cost)`** while the parent pays pair cost only on the sampled 1/32 of ops, plus extra empty pause/resume pairs (2.16/op). Solving `(T+32H)/(T+H)=1.478` gives parent overhead share **~1.5%**; that is enough to produce ~1.48× after ×32. Per-op tick counts (~140–286) are the same order as a few ordered RDTSCP pairs, so **H is a large fraction of each sampled interval**. This matches the earlier Instant split failure (scaled sum 25.56 bn ns vs remaining 5.83 bn ns) without claiming the Instant numbers as this TSC court.

Cause is **identifiable**: (1) parent tick drop on 190 migrated long intervals with children still counted; (2) independent 1/32 scaling of fence-dominated micro-intervals. Not a 2.117× nested-category overlap.

## Does the parent walk window enclose every category?

**In source, yes.** `generate_plays_best_with_context_profiled`: `tsc_start_ordered()` then all `scan_line_inner` / `walk`, then `tsc_end_ordered()`. Category marks are only inside `walk`. Instant `walk_started` is slightly *before* the TSC parent start.

**In recorded ticks, not always.** One AUX mismatch zeros the **entire** parent while category intervals that kept matching AUX still add ticks. Instant ns continue. Those 190 calls contribute **0** to the denominator and **9.37 bn** to the numerator.

## Next measurement / design (do not retune this estimator)

Do **not** rerun this TSC replay or treat scaled occupied/empty/terminal as exclusive shares.

For a later exclusive breakdown of `generate_plays_best` remaining traversal:

1. **Stop independently scaling** 1/32 sampled intervals that include ordered RDTSCP (or Instant) pair cost. Either time **every** op with a paused parent accumulator, or subtract a measured pair cost **before** ×N, or use counts-only + one parent clock.
2. **Do not drop the parent** on a single AUX mismatch while keeping children. Bound parent and children with the same reject rule, or compare children to Instant `walk_elapsed_ns` (here Instant remaining **equals** Instant walk because nested Instant is off).
3. Keep empty `pause`/`resume` around recursive `walk`; that boundary already excludes nested work. The missing exclusive signal is **estimator/parent accounting**, not a missing pause.

Artifacts: this file; source replay `session_checkpoints/2026-12-07-m951-tsc-replay.md` / `.json` / `.py`. Diagnostic only; no Moves/Sec, Win Rate, Macondo, or default change.
