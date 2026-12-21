# M-1015 — serial depth-2 stage hotspot profile + performance screen

**Status:** PREREGISTERED **before** any M-1015 held-out `SearchAgent.choose` or performance profile write. No Macondo; no champion/default change. Profile phase is **hotspot identification only** — not for behavior or strength inference.

## Motivation

Prior opponent-policy knobs (leave-weight **EX-200**, reply-top-4 family, **M-1005** retained partial CRN) are closed or orthogonal. **M-995** is game-level loss evidence only (no turn boards). This cycle measures **where wall time goes** in serial **12×64** depth-2 search, then tests **one** new opt-in allocation optimization on a **held-out** cohort.

**Excluded (do not retune):** M-1002 parallel movegen context cache; M-961 worker scaling; bag-empty/endgame pruned-trie; serial BAI/allocator family; reply-top-4 / `static_equity` / EX-200 leave weighting.

## Phase 1 — profile / selection (development cohort only)

**Fixtures (6):** 101510007, 101510017, 101510027, 101510037, 101510047, 101510057.

**Generation:** `Game.new(seed=fixture)` then **4** greedy plies; decision with **bag ≥ 7**.

**Court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, one worker, `SCRABBLE_ENGINE=rust`.

**Instrumentation:** `diagnostic_depth2_stage_timing=True` only (no treatment flags).

**Search seed:** `fixture_seed ^ 0x1015A000`.

**Stage buckets** (from `SearchStats` / native stage timers, summed per decision):

| Key | Fields |
| --- | --- |
| `root_movegen` | `diagnostic_movegen_ms` |
| `ranking` | `diagnostic_ranking_ms` |
| `trial_setup` | `diagnostic_trial_setup_ms` |
| `trial_body` | `diagnostic_trial_body_ms` |
| `reply_generation` | `diagnostic_reply_generation_ms` |
| `our_response` | `diagnostic_our_response_ms` |
| `inner_movegen` | `reply_generation` + `our_response` |
| `refill_draw` | `diagnostic_refill_draw_ms` |
| `cross_mask` | `diagnostic_cross_mask_ms` |

**Selection rule (cost only; no action/effect use):** For each bucket, median over fixtures of `(bucket_ms / full_decision_wall_ms)`. **Hotspot** = bucket with maximum median share.

**Hypothesis map (frozen before profile execute):**

| Hotspot | Frozen implementation |
| --- | --- |
| `cross_mask` or `trial_body` | Opt-in `search_depth2_reuse_cross_mask_buffer=True` (in-place `pack_cross_masks_into` on full rebuilds) |
| `inner_movegen` | **CLOSED map entry** — `incremental_cross_masks` excluded (**EX-232** ambiguous confirm; **M-993** NOT_SUPPORTED); select a distinct inner-movegen mechanism under a new prereg |
| any other bucket | **NO_CANDIDATE** — close without held-out execute |

Record `selected_hypothesis`, `hotspot_bucket`, and per-bucket shares in `M-1015_profile.json`. Profile output is **descriptive only** for hotspot choice.

**Profile command:**

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1015_depth2_stage_hotspot_performance.py -q
.\.venv\Scripts\python.exe scripts/m1015_depth2_stage_profile.py --validate-only
.\.venv\Scripts\python.exe scripts/m1015_depth2_stage_profile.py --execute
```

## Phase 2 — held-out performance / correctness (after hypothesis freeze)

**Fixtures (12):** 101610007, 101610017, …, 101610117 (step 10). **Forbidden:** all **101510xxx**, **101410xxx**, **101310xxx**, prior M-100x cohorts.

**Search seed:** `fixture_seed ^ 0x1016B000`.

**Arms:** control = baseline court (treatment flags false); treatment = frozen hypothesis only.

**Correctness:** pytest pass; consecutive paired runs per arm identical action digest; `simulations==768`, `depth2_trials_fallback_depth1==0`, `depth2_cap_hit==false` every position.

**Speed gates (prospective):** root wall geomean ratio treatment/control **≤ 0.95** with position-bootstrap 95% CI upper **< 1.00**; worst single-position wall ratio **≤ 1.25**. CPU geomean recorded; same gates on CPU desirable but wall primary.

**Disposition:** pass → retain opt-in for later external strength evaluation (no default, no strength claim). Fail → scoped-revert **M-1015-only** Rust/Python wiring for `reuse_cross_mask_buffer`; artifacts retained.

**Held-out command (exact; once):**

```text
cd mitsake
.\.venv\Scripts\python.exe scripts/m1015_depth2_performance_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1015_depth2_performance_screen.py --execute
```

No `--overwrite`. No ad hoc `python -c` probes on **101610xxx**.

## Artifacts

- Profile: `M-1015_profile.json` / `M-1015_profile.md`
- Screen: `M-1015_performance.json` / `M-1015_performance.md`, closeout `M-1015_depth2_stage_hotspot_performance_closeout.md`
- Runners: `mitsake/scripts/m1015_depth2_stage_profile.py`, `mitsake/scripts/m1015_depth2_performance_screen.py`
- Tests: `mitsake/tests/test_m1015_depth2_stage_hotspot_performance.py`