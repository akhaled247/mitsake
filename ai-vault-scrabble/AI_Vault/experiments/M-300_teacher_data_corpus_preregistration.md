# M-300 — Grouped teacher-action corpus collection

**Status:** preregistered, collection-only  
**Date:** 2026-11-05  
**Seed registration:** `20265921-20265955` in `docs/plan/benchmark-seeds.md`  
**Purpose:** expand the integrity-passing M-299 pilot into disjoint grouped train, validation, and test cohorts. This is not a strength panel.

## Question

Can the M-299 public-state collector produce enough independent game groups and teacher-action labels for an offline supervised baseline while retaining complete-game group splits and the 6-second decision deadline?

M-299 validated the schema on five games (59 decisions) but did not provide enough independent groups for train/validation/test. M-300 collects 35 additional games with an unchanged teacher and frozen split by seed. No model will be fit or tuned as part of this collection task.

## Frozen teacher and schema

Reuse M-299's exact Rust depth-2 teacher and public-state/action schema: 5,750ms internal cap, 6,000ms total decision deadline, cooperative movegen, 250ms reserve, 12 nominal candidates / 8 trials, `equity_score_union`, uniform unseen-rack sampling, `max_score` reply, legacy spread utility, spread objective, exact endgame enabled at threshold 6. Label is the chosen teacher action, represented by a canonical candidate ID and one derived `teacher_chosen` bit per candidate. It is a pairwise imitation target, not an action-value estimate.

Reuse the pinned Macondo v0.13.8 CGP `macondo-simming` game generator and NWL23. Record only `PublicView`, legal candidate rows, timing, and diagnostics. Prohibit opponent rack identities, private racks, actual bag contents/order, and oracle fields. Run Rust/Python candidate legality parity on captured rows before admitting them to any split.

## Frozen groups and collection batches

All seed groups are disjoint by full `(seed, game_index)`:

| Split | Seeds | Games | Eligibility |
|---|---:|---:|---|
| Training | `20265921-20265939` plus M-299 `20265916-20265920` | 24 total | Training only |
| Validation | `20265940-20265947` | 8 | Checkpoint/hyperparameter selection only |
| Test | `20265948-20265955` | 8 | Untouched until model/config is frozen |

Run serially in blocks no larger than five games. Each block has a 2-hour wall cap; total M-300 effort is capped at 8 hours. Use a consistent teacher and output schema in every block. The seed list and split must not change after labels are inspected.

## Gates

**Corpus integrity passes** only if every started game is recorded as complete or explicitly incomplete; every admitted row validates; regenerated legal candidate identities match the serialized candidate slate; all teacher labels are aligned; hidden-field audit reports zero leaks; and every teacher decision returns within 6,000ms. Report per-split games, positions, candidate counts, label coverage, latency distribution, cap hits/fallbacks, batch wall times, and hashes.

If a 2-hour batch cap or the 8-hour task cap stops collection, retain all output, mark unstarted seeds unused and started incomplete games consumed, and report the exact completed split counts. Do not silently reassign those seeds. An incomplete split does not qualify for fitting or test claims; register replacement seeds and amend the split protocol before continuing.

No strength inference is permitted. This collection cannot clear a ladder rung. Any later model screen requires a separate frozen model, matched-compute control, focused correctness/parity checks, release build, and fresh strength-panel seed registration. Formal promotion remains a separate significant-win confirm on the frozen EX-182 court.
