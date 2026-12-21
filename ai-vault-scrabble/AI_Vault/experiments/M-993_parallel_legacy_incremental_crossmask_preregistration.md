# M-993 preregistration: incremental cross-mask refresh in parallel legacy trials

**Status:** prospective — registered before implementation and timing.

## Hypothesis

Serial depth-two search can already refresh cross masks incrementally via `update_cross_masks` when `incremental_cross_masks` is enabled. The pure-Rust `parallel_legacy_trial_value` path still calls `pack_cross_masks` after every ply placement inside worker trials. Reusing the validated incremental updater there (when explicitly enabled through a diagnostic hook) will preserve trial values while reducing per-trial mask work on the parallel rollout path exercised by `search_parallel_rollouts`.

## Mechanism and provenance

- **Source:** local `mitsake/scrabble_native/src/board.rs::update_cross_masks` (same contract as EX-232 / serial `INCREMENTAL_CROSS_MASKS_ENABLED`); behavioral reference: standard incremental cross-check maintenance after a placement (Gordon-style movegen precondition).
- **Change:** `refresh_parallel_legacy_masks` in `search.rs` selects full rebuild vs incremental update based on thread-local `PARALLEL_LEGACY_INCREMENTAL_MASKS_ENABLED` (default **false**). Diagnostic API `set_parallel_legacy_incremental_cross_masks` toggles treatment without changing `SearchAgent` defaults.
- **Distinct from:** M-992 per-worker mask **buffer reuse**; M-991 trusted legality scoring; M-990 word-map; serial-only `incremental_cross_masks` Python flag; M-346 shadow bounds.

## Correctness gate

- `parallel_legacy_trial_value_matches_full_rebuild_masks` Rust test: incremental-on vs default-off must return identical `Option<f64>` and update >0 mask entries when on.
- `cargo test incremental_cross_mask_trial_tests parallel_legacy_trial_value_matches_full_rebuild_masks --lib`.
- Diagnostic run: on every measured decision, require identical chosen notation, `depth2_trials_full`, `depth2_trials_fallback_depth1`, and `depth2_cap_hit`.

## Performance screen (local, no games/Macondo/official seeds)

- **Court:** frozen EX-182 parallel slice — `rollout_depth=2`, `candidates=12`, `trials=8`, `candidate_pool=equity_score_union`, `search_parallel_rollouts=True`, `rollout_depth_ms_cap=2500`, `reply_eval=max_score`, `rollout_utility=legacy`, native engine, `seed=0` per position.
- **Cohort:** three fresh public positions from deterministic greedy self-play games (`GreedyAgent` vs `GreedyAgent`) with seeds **99310007**, **99310017**, **99310027** (not M-990/M-991/M-992 fixtures).
- **Protocol:** one warmup plus **8 alternating** control/treatment whole-decision wall samples per position on the **same** rebuilt extension; control = hook **false**, treatment = hook **true**; toggle hook between samples.
- **Primary:** median treatment/control wall ratio per position; screen **pass** only if median-of-position-medians **≤ 0.95** and treatment pooled p90 is not more than **5%** slower than control p90.
- **Integrity:** if parity counters or notation diverge on any sample, stop and revert M-993 hunks only.

## Decision

Pass → retain diagnostic hook and implementation for a later default/on-by-default promotion route (no champion change from this screen). Fail or parity break → remove only M-993 `search.rs`/`lib.rs` hunks and record exact metrics. No strength, game-total time, Macondo, official seed, full suite, or commit from this route.