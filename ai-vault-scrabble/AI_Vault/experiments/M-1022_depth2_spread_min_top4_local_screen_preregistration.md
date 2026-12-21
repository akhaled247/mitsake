# M-1022 — depth-2 `spread_min_top4` vs `score` (fresh cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1022_depth2_spread_min_top4_closeout.md`; profile `M-1022_profile.json`. Authorized by **M-1021** diagnostic **AUTHORIZE_FUTURE_OPT_IN_PREREG** only. **Not** M-1011 **101110xxx** rerun (M-1011 **INTEGRITY FAIL**). **No** Macondo / official seeds on this route.

## Motivation

**M-1021** (fixtures **102110007–102110117**, no SearchAgent treatment) measured top-4 **score** reply spread-proxy dispersion: reply-change potential **12/12**, median gap **5.343** (`M-1021_diagnostic.json`). **Hypothesis:** pessimistic spread-min reply among opponent top-4 score lines improves held-out depth-2 spread regret on the serial **12×64** court at acceptable wall cost.

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `spread_min_top4` |

On opponent reply ply only: enumerate top-4 **score** replies; for each evaluate  
`root_score − reply_score + best_counter_score + own_leave − opponent_leave_after_reply`  
(max-score counter, leaves, **no** bag refill between reply and counter). Pick minimizing reply. Opt-in only (`spread_min_top4` in `search.rs`).

**Activation telemetry:** thread-local cumulative activations (chosen reply ≠ max-score among top-4); runner measures **per-`choose()` delta** around each arm (M-1012 pattern; fixes M-1011 cumulative-counter integrity bug).

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

## Local court

**Fixtures (12):** **102210007 … 102210117** (step 10). Greedy plies **4**; bag ≥ **7** at decision.

**Search seed:** `fixture_seed ^ 0x1022A000`. Held-out regret: **32** racks via `diagnostic_shared_trial_racks` with `fixture_seed ^ 0x1022B000`.

**Forbidden cohorts:** **101110xxx**, **102110xxx**, **102010xxx**, and all fixture families listed in `m1022` `seed_exclusion_errors()`; official Macondo blocks unchanged (**next unused official seed remains 20301475** — not invoked here).

## Prospective gates (outcome-blind)

**Correctness:** M-1022 focused pytest; repeatable actions; `simulations==768`, no fallback, no cap; control spread-min activation delta **0** every position; treatment activation delta **> 0** on **≥ 6 / 12**.

**Effect:** root action differs **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**; CPU geomean descriptive.

**Disposition:** fail → **NO ADVANCE**, scoped revert of M-1022 Rust/`agents.py` hunks only; pass → **retain opt-in** pending external evaluation; **no** champion default; **no** commit unless separate external hurdle met.

## Commands

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1022_depth2_spread_min_top4_screen.py -q
.\.venv\Scripts\python.exe scripts/m1022_depth2_spread_min_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1022_depth2_spread_min_top4_local_screen.py --execute --overwrite
```