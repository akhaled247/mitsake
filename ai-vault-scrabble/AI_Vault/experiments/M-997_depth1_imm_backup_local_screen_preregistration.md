# M-997 — depth-1 pessimistic immediate-backup trial evaluation (local held-out screen)

**Status:** PREREGISTERED LOCAL DEVELOPMENT SCREEN; no implementation, games, Macondo, or official seeds at registration time.

## Motivation and hypothesis

M-996 closed **NO ADVANCE**: 6×64 trials vs frozen 6×4 under a shared 2,500 ms ceiling against pinned Macondo v0.13.9 SIMMING_BOT did not support the “more trials → better competitive outcomes” hypothesis (mean paired cluster spread Δ **−4.35**, two-sided 95% CI **[−33.14, +24.44]**; final-score W-D-L **0-0-40** both arms; all preregistered advance gates failed). Turn telemetry suggested a recurring descriptive pattern—low-score Mitsake placements followed by large Macondo immediate replies—but that ranking is extreme-value selected and not causal; **do not** tune or validate on M-996 captured boards/racks/seeds.

**Hypothesis:** at depth 1, evaluating root trials with an opt-in **pessimistic immediate-backup** response model (reusing existing `imm_backup_trial_value` / `imm_backup_response_value` in `mitsake/scrabble_native/src/search.rs`) will improve chosen actions on a held-out opponent-rack proxy versus the current control (score minus best-score reply plus leave), without unacceptable root-decision wall cost.

## Mechanism

| Aspect | Control | Treatment |
| --- | --- | --- |
| Depth-1 legacy root trial loop | Current production path: move score minus best **max_score** reply plus leave | Same loop structure; trial value via pessimistic immediate backup |
| Opponent rack at root search | Per existing depth-1 sampling | Sampled rack for reply enumeration |
| Reply candidates | Best by score (control) | Best by score **and** best static-equity reply in sampled rack |
| Consequences | Existing control arithmetic | Include immediate counter/refill through `imm_backup_response_value` / backup function |
| Default | Unchanged champion behavior | New option **false** by default; no champion/default change |

Python/native bridge receives an explicit opt-in selector **only if** wiring cannot be isolated to Rust diagnostic kwargs already used elsewhere.

**Distinct from:** M-996 trial-count scaling; depth-2 serial/parallel packages; M-968+ Macondo strength courts; using M-996 turn-diagnostic positions as a validation cohort.

## Local screen court (no Macondo, no official seeds)

This route is limited to **newly generated** greedy midgame public positions from local fixture seeds only. It **must not** use the M-996 official seed block **20301075–20301094**, M-996 captured boards/racks, or turn-diagnostic intervals as inputs. Fixture seeds **9971xxxx** are **not** added to `docs/plan/benchmark-seeds.md` or any official seed registry.

**Fixture seeds (12 positions):** 99710007, 99710017, 99710027, 99710037, 99710047, 99710057, 99710067, 99710077, 99710087, 99710097, 99710107, 99710117.

**Pre-registration collision scan:** exact-ID grep across `docs/plan/benchmark-seeds.md`, `RESEARCH_LOG.md`, `TASK.md`, and `AI_Vault/` found **no hits** before this registration.

**Per-position paired comparison:**

- Control vs treatment on the **same** board, rack, candidate pool, depth **1**, fixed search seed, **6 candidates × 4 trials** (frozen M-996 baseline trial budget, not 6×64).
- Treatment toggle is the **only** intended engine difference.
- **Held-out evaluation:** for each position, after actions are chosen under control/treatment search samples, evaluate chosen actions on a **separately generated** set of **32** opponent racks per position, disjoint from racks used inside root-search sampling, using the same existing pessimistic immediate-backup value function.
- Record per position: paired backup-value difference (treatment minus control on held-out racks), chosen action identity (notation), and root-decision wall time both arms.

## Prospective gates

**Correctness (fail any → scoped revert of cycle-owned M-997 hunks + log exact reason):**

1. Flag **off:** behavior bit-for-bit equal to legacy depth-1 path on the frozen court settings.
2. Flag **on:** deterministic chosen action and trial values at fixed search seed on every position (repeatable across two consecutive runs).

**Local effect (proxy; not Macondo strength):**

3. Held-out mean paired backup-value gain **≥ +2.0** points per action **and** position-bootstrap 95% CI lower bound **> 0**.
4. Treatment changes chosen action on **≥ 4 / 12** positions.

**Cost:**

5. Candidate geometric-mean root-decision wall ratio (treatment/control) **≤ 2.5** across positions **and** worst single position ratio **≤ 4.0**.

**Disposition:**

- Any correctness gate fail or miss on effect/cost gates → scoped revert; record metrics and failure mode in `RESEARCH_LOG.md`.
- All gates pass → retain **opt-in only** for a **separately preregistered** fresh-seed external strength test, after route-required full correctness checks (`CONSTRAINTS.md`); **never** promote defaults from this proxy screen alone.

## Limitations

- Twelve freshly generated positions are a **development screen**, not independent confirmation of playing strength.
- Held-out immediate-backup value is a **proxy**, not Macondo win rate or spread.
- M-996 no-advance result does not justify trial-count scaling; M-997 tests response pessimism inside the baseline 6×4 budget.
- Any future ranking of “bad intervals” from game telemetry remains descriptive and selection-biased.

## Artifacts (planned)

- Profile JSON/MD under `AI_Vault/experiments/M-997_*` after execution.
- Runner script name to be recorded in freeze manifest before first decision (not invoked at preregistration).