# M-1033 — depth-2 phase-stream reply vs max_score (late-game cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Profile `M-1033_profile.json`; closeout `M-1033_depth2_phase_stream_reply_late_game_closeout.md`. **No** Macondo / official seeds (**20301475** unchanged).

## Motivation

**M-1033_source_selection_analysis.md** — midbag **M-1022–M-1031** inner/admission levers rarely moved root (**0–3/12**). **M-1032** shows Monte Carlo rank noise at **n=8** but no distinct allocator. Macondo **SIMMING** reply policy is **bag-phase softmax** (T6/T4), implemented as **`equity_softmax_phase_stream`** (**M-633**). **M-649** tested vs Macondo at **1200 ms**; **M-1029** tested **`max_equity`**, not phase stream. This route tests **root choice** on a **fresh late-bag** cohort (**unseen 9–14**).

## Mechanism

| Arm | `reply_eval` |
| --- | --- |
| Control | `max_score` |
| Treatment | `equity_softmax_phase_stream` |

**Shared:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=6000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `exact_endgame=true`, threshold **6**, uniform rack model, no partial-CRN / pair trials / clock policy change. `SCRABBLE_ENGINE=rust`. `decision_trace=true` (candidate mean telemetry only).

**No new engine hunks** — existing opt-in reply mode only.

## Local court

**Fixtures (12):** **103310007 … 103310117** (step 10). Greedy warm-up until **9 ≤ bag_count + opponent_rack_size ≤ 14** (max **40** plies). Feasibility preflight requires all **12** seeds in band.

**Search seed:** `fixture_seed ^ 0x1033A000`. Held-out regret: **32** racks via `diagnostic_shared_trial_racks` with `fixture_seed ^ 0x1033B000`.

**Forbidden cohorts:** all prefixes in runner `seed_exclusion_errors()` including **102210xxx–103210xxx**; no official seed invocation.

## Prospective gates (outcome-blind)

**Correctness:** focused pytest; repeatable actions per arm; legal plays; **`simulations==768`**, no fallback, no cap hit both arms; treatment reply policy active on **≥ 6 / 12** positions (per-root candidate means differ, else per-root visit vectors differ — 6 s cap may omit means while trials complete).

**Effect:** root action differs **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**; CPU geomean descriptive.

**Disposition:** fail → **NO ADVANCE** (no engine revert — mode pre-exists); pass → retain opt-in for external evaluation; **no** default/commit.

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1033_depth2_phase_stream_reply_late_game_screen.py -q
.\.venv\Scripts\python.exe scripts/m1033_depth2_phase_stream_reply_late_game_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1033_depth2_phase_stream_reply_late_game_local_screen.py --execute --overwrite
```