# M-1002 — parallel trial worker movegen board-context cache (local EX-182 screen)

**Status:** PREREGISTERED **before** any M-1002 paired `SearchAgent.choose` or profile write. No Macondo, no official seeds, no champion/default change.

## Selection (distinct from closed routes)

| Closed / out of scope | Why not retuned |
| --- | --- |
| M-1001 `imm_backup` | NO ADVANCE; fixtures **100110xxx** |
| M-990–M-993 cross-mask / word-map | REVERTED / NOT_SUPPORTED |
| M-976–M-980 draw order | NO meaningful gain / integrity stops |
| M-998/M-1000 `score_exch` | Local **9981xxxx** cohort + Macondo integrity stop |

**Hypothesis:** On the frozen EX-182 **parallel** 12×8 legacy court, enabling the existing `MovegenBoardContext` cache inside each parallel trial worker (`WorkerMovegenCacheScope`) preserves exact trial values and root actions while lowering whole-decision wall time versus control (cache off).

**Provenance:** EX-245/EX-251 serial `search_depth2_movegen_context_cache`; `movegen.rs::WorkerMovegenCacheScope`; gap matrix row on reply movegen share (M-951). Mechanism drafted as M-994; **M-1002** is the executed route with fresh fixtures.

## Mechanism

| Arm | Setting |
| --- | --- |
| Control | `search_parallel_trial_movegen_context_cache=False` |
| Treatment | `search_parallel_trial_movegen_context_cache=True` |
| Shared court | `search_parallel_rollouts=True`, `rollout_depth=2`, `candidates=12`, `trials=8`, `rollout_depth_ms_cap=2500`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `rollout_utility=legacy`, one logical worker pool (4 threads), `SCRABBLE_ENGINE=rust` |

**Code change this cycle:** wire opt-in flag through Python → `search_choose_depth2` → `run_parallel_legacy_jobs(..., trial_movegen_context_cache=flag)` (worker thread scope only).

## Local court

**Fixtures (12):** 100210007, 100210017, …, 100210117 (step 10).

**Position generation:** `Game.new(seed=fixture)` then **4** greedy plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1002B000`.

**Forbidden fixture families:** 9941xxxx, 9931xxxx, 9971xxxx, 9981xxxx, 100110xxx, M-951 bag-empty states, official **20301075–20301394**.

## Protocol

Per position: **one** control warmup (discarded), then **8** alternating control/treatment whole-decision wall samples (same frozen game + search seed each call).

## Prospective gates

**Correctness**

1. Focused M-1002 pytest nodes **pass** (construction guard + parity).
2. Every alternating pair: identical move notation/digest, `depth2_trials_full`, `depth2_trials_fallback_depth1`, `depth2_cap_hit`, legal apply.

**Performance (local throughput; not Macondo strength)**

3. Median treatment/control wall ratio per position; **pass** if median-of-position-medians **≤ 0.95**.
4. Treatment pooled p90 wall not more than **5%** slower than control p90.

**Disposition:** parity fail → scoped revert of M-1002 hunks. Speed fail → remove flag wiring; record metrics. Speed pass → retain opt-in only (no default).

## Artifacts

- Runner: `mitsake/scripts/m1002_parallel_trial_movegen_cache_screen.py`
- Results: `experiments/M-1002_profile.json`, `M-1002_profile.md`