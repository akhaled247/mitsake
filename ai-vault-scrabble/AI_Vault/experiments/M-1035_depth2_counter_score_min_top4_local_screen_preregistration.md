# M-1035 — depth-2 counter-score-min top-4 opponent reply vs max-score (fresh cohort; M-1034 recovery)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** / **SCOPED REVERT** (2026-12-13). Closeout `M-1035_depth2_counter_score_min_top4_closeout.md`; profile `M-1035_profile.json`. Single execute **~883 s**; exit **1**.

## Motivation

**M-1034** registered the same mechanism on fixtures **103410007–103410117** but execute was **interrupted** with **no** `M-1034_profile.json`; cohort **retired** (`M-1034_depth2_counter_score_min_top4_integrity_stop_closeout.md`). **M-1035** repeats the **identical prospective gates and court** on a **fresh** fixture block and RNG salts only — not evidence reuse of **103410xxx**.

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `counter_score_min_top4` |

Same as M-1034: opponent reply ply — top-4 by score; pick reply minimizing our best immediate **score** counter; own-response max-score; `last_counter_score_min_top4_activation_count` telemetry.

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=6000`, `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, no partial-CRN / pair trials, `SCRABBLE_ENGINE=rust`.

## Fixtures

**12 seeds:** **103510007 … 103510117** (step 10). **4** greedy warm-up plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1035A000`. Held-out regret: **32** racks, seed `fixture_seed ^ 0x1035B000`.

**Forbidden:** **103410xxx** (M-1034 retired) plus runner `seed_exclusion_errors()` (includes **102210xxx–103410xxx** prior cohorts). **No** official Macondo seeds (**20301475** not invoked).

## Gates (outcome-blind; identical to M-1034)

**Correctness:** focused pytest; repeatable actions; **768** simulations/arm; no fallback; no cap hit; control activation **0**; treatment activation **> 0** on **≥ 6 / 12** positions.

**Effect:** root action differs **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**.

**Disposition:** fail → scoped revert of `counter_score_min_top4` hunks only; pass → retain opt-in; no default/Macondo/commit.

## Validation

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1035_depth2_counter_score_min_top4_screen.py -q
.\.venv\Scripts\python.exe scripts/m1035_depth2_counter_score_min_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1035_depth2_counter_score_min_top4_local_screen.py --execute
```

Runner writes `M-1035_process_status.json` during execute; capture stdout/stderr to `M-1035_execute_stdout.log` / `M-1035_execute_stderr.log`. **No** `--overwrite` on profile (single shot).