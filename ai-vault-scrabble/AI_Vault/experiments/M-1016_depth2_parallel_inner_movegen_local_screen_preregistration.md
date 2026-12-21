# M-1016 — serial depth-2 parallel inner lane `generate_plays_best`

**Status:** PREREGISTERED before any held-out `SearchAgent.choose` or `M-1016_performance.json` write. No Macondo; no champion/default change; no strength inference from local timings.

## Motivation

**M-1015** profile: `inner_movegen` median share **~0.94** of depth-2 trial body; `cross_mask` **~0.01**. Dominant cost is trial reply/counter `generate_plays_best`, not cross-mask work.

**Excluded (closed / duplicate — do not retune):**

- **EX-232** `incremental_cross_masks` — ambiguous confirm, no rung advancement (`EX-232_incremental_crossmask_results.md`)
- **M-993** parallel incremental cross-mask — NOT_SUPPORTED
- M-992/M-1015 cross-mask reuse paths
- **M-1002** parallel trial worker movegen board-context cache
- **EX-245** serial `search_depth2_movegen_context_cache` (exploration stop / crushed screen)

## Mechanism (frozen)

**Treatment:** opt-in `search_depth2_parallel_inner_movegen=True` — for inner-trial `generate_plays_best` only, partition board lanes across **4** workers (`generate_plays_best_with_context_parallel` in `mitsake/scrabble_native/src/movegen.rs`), merge in serial lane order with `beats_incumbent`. **Control:** baseline serial scan.

**Source paths:** `movegen.rs` (`generate_plays_all_parallel`, `generate_plays_best_with_context_parallel`); survey `M-304_parallel_anchor_movegen_survey.md` (lane-parallel generation distinct from cross-mask / context cache). Root `parallel_root_movegen` unchanged.

## Court

Serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, one worker, `SCRABBLE_ENGINE=rust`.

## Held-out cohort (fresh; one invocation)

**Fixtures (12):** `101710007`, `101710017`, …, `101710117` (step 10).

**Forbidden:** `101510xxx`, `101610xxx`, prior M-100x/M-1015 performance cohorts.

**Search seed:** `fixture_seed ^ 0x1017B000`.

## Correctness

Focused pytest pass; consecutive paired control/treatment runs per fixture identical action digest; `simulations==768`, `depth2_trials_fallback_depth1==0`, `depth2_cap_hit==false` every position.

## Performance gates (prospective)

Root wall geomean ratio treatment/control **≤ 0.95** with position-bootstrap 95% CI upper **< 1.00**; worst single-position wall ratio **≤ 1.25**. CPU geomean recorded; wall primary.

## Stop conditions

- Integrity failure (work/parity/cap) → **NO INFERENCE**; scoped-revert M-1016 engine hunks only.
- Gates fail → **REVERT** opt-in wiring; retain artifacts.
- Gates pass → **RETAIN OPT-IN** for later external evaluation (no default, no strength claim).

## Commands

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1016_depth2_parallel_inner_movegen.py -q
.\.venv\Scripts\python.exe scripts/m1016_depth2_parallel_inner_movegen_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1016_depth2_parallel_inner_movegen_screen.py --execute
```

No `--overwrite`. No ad hoc probes on **101710xxx** before execute.

## Artifacts

- `M-1016_performance.json` / `M-1016_performance.md`
- Closeout `M-1016_depth2_parallel_inner_movegen_closeout.md`
- Runner `mitsake/scripts/m1016_depth2_parallel_inner_movegen_screen.py`
- Tests `mitsake/tests/test_m1016_depth2_parallel_inner_movegen.py`