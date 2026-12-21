# M-1031 preregistration — near-score root admission with matched fixed-12 cardinality

**Experiment ID:** M-1031  
**Date registered:** 2026-12-13 (before execute)  
**Official seeds:** none; pointer remains **20301475** RESERVED_NOT_INVOKED.

## Rationale (M-1030 integrity)

M-1030 failed the **equal-work** gate: control `equity_score_union` evaluated **12–18** roots while treatment `equity_score_union_near_score_top12` fixed **12**, invalidating wall comparisons and blocking a fair effect read. M-1031 repeats the near-score admission hypothesis on a **fresh cohort** with **matched cardinality**: both arms use exactly **12** unique roots and **64** trials per root (**768** complete depth-2 trials per arm).

## Hypothesis

High-tactical score lines omitted from a truncated union may enter under near-score widening; if so, depth-2 spread regret should improve without unfair work skew.

**Treatment (opt-in):** `candidate_pool=equity_score_union_near_score_top12` — score discovery **18**, merge with top-12 equity, compress to **12** roots prioritizing plays within **15** points of max score (same band as `opponent_belief._counterfactual_choice_supported`).

**Control (matched work):** `candidate_pool=equity_score_union_fixed12` — standard equity∪score merge, then **truncate to exactly 12** roots by static equity order (preserves union *semantics* at fixed cardinality; not the unbounded union of M-1030).

**Shared court:** serial **12×64 @ 6000 ms** spread; `depth2_inner_eval=score`; frozen to M-1022 local screen knobs otherwise.

**Distinctness:** not M-1030 invalid-equal-work cohort (**103010xxx**); not `equity_score_union_capfill` round-robin semantics as control; not inner/reply/clock/belief routes closed M-1022–M-1029.

## Fixtures

- Fresh midbag cohort **103110007–103110117** (12 seeds, stride 10); greedy **4** warm-up plies; bag ≥ **7** at decision.
- `search_rng_xor = 0x1031A000`, held-out oracle `held_out_rng_xor = 0x1031B000`, **32** worlds.

## Arms

| Arm | `candidate_pool` | `depth2_inner_eval` |
| --- | --- | --- |
| Control | `equity_score_union_fixed12` | `score` |
| Treatment | `equity_score_union_near_score_top12` | `score` |

## Gates (prospective)

| Gate | Rule |
| --- | --- |
| Integrity | Repeatable actions; legal moves; **768** full trials/arm; **12** unique roots/arm; no cap hit or depth-1 fallback |
| Activation | Root support differs control vs treatment on ≥ **6/12** positions |
| Effect | Root action differs on ≥ **3/12** positions |
| Regret | Mean held-out spread regret reduction ≥ **0.25** (32-world oracle on **control fixed12** ranked pool) |
| Cost | Root wall geomean ratio ≤ **1.35**; worst position ≤ **2.0** |

## Disposition rules

- **GATES_PASSED:** retain opt-in only; no default/champion/Macondo claim.
- **GATES_FAILED:** scoped revert of `equity_score_union_near_score_top12` and `equity_score_union_fixed12` ranking hunks in `search.rs` / `agents.py`; keep prereg, runner, profile, closeout.

## Pre-execute diagnostic (seedless, same fixtures)

Record per fixture: fixed12 vs near-score support sizes (must be 12 when ≥12 legal union width), whether supports differ, and count of band plays in union-not-fixed12 list. Logged in profile `root_support_diagnostic`.