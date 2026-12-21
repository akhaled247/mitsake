# M-1034 — depth-2 counter-score-min top-4 opponent reply vs max-score (local seedless screen)

**Status:** CLOSED **INTERRUPTED_NO_INFERENCE** (2026-12-13). Cohort **103410007–103410117** **RETIRED**; closeout `M-1034_depth2_counter_score_min_top4_integrity_stop_closeout.md`. Execute **forbidden** on this registration — use **M-1035** for a fresh cohort.

## Motivation

- **M-1032** root trial-uncertainty diagnostic: **12/12** positions show Monte Carlo rank noise (median bootstrap wrong-top-1 **0.7925**); no distinct fixed-trial allocator remains authorized.
- **M-1007** `threat_min_top4` (minimize our **static-equity** counter among top-4 score replies) improved held-out spread regret (**+1.170** mean) but failed action-change gates and was reverted; mechanism differed from max-score reply.
- **Hypothesis (distinct):** among the opponent’s top-**4** **score** replies, selecting the reply that **minimizes** our **best immediate score** counter (one-ply pessimistic score threat, not equity/threat/spread-min) moves root choice on midbag positions without allocator or reply-stream retunes.

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `counter_score_min_top4` |

**Treatment:** opponent reply ply only — enumerate top-4 by score; pick reply with **minimum** our `generate_plays_best` (score) counter on post-reply board with root rack before own refill. Own-response ply remains max-score. Diagnostic `last_counter_score_min_top4_activation_count` increments per depth-2 trial when chosen reply ≠ top-score reply in that top-4 set.

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=6000`, `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, no partial-CRN / pair trials / clock-policy change, `SCRABBLE_ENGINE=rust`.

**Excluded / not this cycle:** spread/threat/opp_leave/own_leave top-4 family retunes; equity charge; static equity; phase-stream reply (M-1033); allocators (M-1032); near-score admission; exchange posterior; counter_search (EX-224).

## Fixtures

**12 seeds:** **103410007 … 103410117** (step 10). **4** greedy warm-up plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1034A000`. Held-out regret: **32** racks, seed `fixture_seed ^ 0x1034B000`.

**Forbidden prefixes:** runner `seed_exclusion_errors()` (includes **102210xxx–103310xxx** cohorts).

## Gates (outcome-blind)

**Correctness:** focused pytest; repeatable actions; legal plays; **768** simulations/arm; no fallback; no cap hit; control activation **0**; treatment activation **> 0** on **≥ 6 / 12** positions.

**Effect:** root action differs **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**.

**Disposition:** fail → scoped revert of M-1034 hunks only; pass → retain opt-in; no default/Macondo/commit.

## Validation allowed

Focused `tests/test_m1034_depth2_counter_score_min_top4_screen.py`; `validate-only` + `--execute` on runner. No official seeds / Macondo / games.