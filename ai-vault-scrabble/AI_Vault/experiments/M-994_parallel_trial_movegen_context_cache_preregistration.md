# M-994 preregistration: per-worker movegen board context cache on parallel legacy trials

**Status:** prospective — registered before implementation and timing.

## Hypothesis

Depth-two parallel legacy rollouts (`parallel_legacy_trial_value`) call `generate_plays_best` many times per decision on the same board bytes with different racks. Board-derived anchor and lane-index data (`MovegenBoardContext`) is identical for equal boards. EX-245/EX-251 validated this cache on **serial** depth-2 reply generation; `agents.py` and Rust currently forbid combining that flag with `search_parallel_rollouts`. Thread-local movegen caches are already safe per worker thread. Enabling the existing opt-in cache **only inside parallel trial worker threads** should preserve exact trial values while lowering reply/counter movegen work on the EX-182 parallel 12×8 court.

## Mechanism and provenance

- **Source:** Gordon (1994) / Appel–Jacobson (1988) anchor-based generation; Mitsake `movegen.rs::MovegenBoardContext` and `generate_plays_best` cache path (EX-245 `search_depth2_movegen_context_cache`).
- **Change:** new diagnostic flag `search_parallel_trial_movegen_context_cache` (default **false**). When true on the frozen EX-182 parallel legacy court, each `run_parallel_legacy_jobs` worker enables thread-local `MOVEGEN_CONTEXT_CACHE` for its trial batch and clears on worker exit. Main-thread root generation unchanged.
- **Distinct from:** M-993 incremental cross-mask; M-992 mask buffer reuse; M-991 trusted scoring; M-990 word-map; serial-only EX-257 eager child priming; M-346 shadow bounds; M-951 compact dedup.

## Correctness gate

- Rust test: same `parallel_legacy_trial_value` inputs with worker cache off vs on → identical `Option<f64>`.
- Diagnostic run: identical chosen notation, `depth2_trials_full`, `depth2_trials_fallback_depth1`, and `depth2_cap_hit` on every paired sample.
- Focused pytest touching the new SearchAgent kwarg (construct + one choose on miniature court if present).

## Performance screen (local, no games/Macondo/official seeds)

- **Court:** EX-182 parallel slice — `rollout_depth=2`, `candidates=12`, `trials=8`, `candidate_pool=equity_score_union`, `search_parallel_rollouts=True`, `rollout_depth_ms_cap=2500`, `reply_eval=max_score`, `rollout_utility=legacy`, native engine, `seed=0`.
- **Cohort:** three fresh greedy midgame positions from greedy self-play with seeds **99410007**, **99410017**, **99410027** (not M-990–M-993 fixtures).
- **Protocol:** one warmup plus **8 alternating** control/treatment whole-decision wall samples per position on one rebuilt extension; control = flag **false**, treatment = **true**.
- **Primary:** median treatment/control wall ratio per position; screen **pass** only if median-of-position-medians **≤ 0.95** and treatment pooled p90 is not more than **5%** slower than control p90.
- **Integrity:** parity failure → stop and remove only M-994 hunks.

## Decision

Pass → retain opt-in flag for a later promotion route (no champion/default change from this screen). Fail or parity break → remove M-994 hunks only. No strength, game-total time, Macondo, official seed, full suite, or commit from this route.