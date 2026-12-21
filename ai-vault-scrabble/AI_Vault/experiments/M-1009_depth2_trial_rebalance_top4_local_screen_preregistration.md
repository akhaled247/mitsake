# M-1009 — depth-2 equity-weighted trial rebalance top-4 (local seedless screen)

**Status:** **CLOSED / DUPLICATE BEFORE INVOCATION** (2026-12-13). Do not measure.

## Closure (audit trail)

This route duplicated **EX-199** `search_depth2_trial_rebalance_top_k` (top-4 inverse-gap trial reallocation on the EX-182 depth-2 court). `EX-199_scrun_results.md` reports 5-game mean spread **−59.6** (95% CI **−114.1, −5.1**); confirm not run. Historical NWL23 plan: margin-weight / trial-rebalance **falsified**; **M-199** must not repeat **EX-199**. No `M-1009_profile*`, no runner execute, no official seeds. Closeout `M-1009_selection_stop_closeout.md`.

## Motivation (source-backed)

- M-1008 showed retained M-1005 partial CRN **failed** the Macondo primary spread bar and used **~+8.2 s/game** more Mitsake decision wall (descriptive); **do not retune M-1005** on that cohort.
- Under fixed **12×64** trial budgets, uniform root trial counts may waste depth-2 work on low-equity roots while starving near-leaders (`depth2_trial_allocation` in `scrabble_native/src/search.rs`: inverse equity-gap weights on top-*K* roots, M-158/M-174 court knobs).
- **Hypothesis:** `depth2_trial_rebalance_top_k=4` reallocates the same **768** complete trials toward higher-equity roots and reduces held-out depth-2 spread regret at acceptable root wall vs uniform (`0`).

## Mechanism

| Arm | `depth2_trial_rebalance_top_k` |
| --- | --- |
| Control | `0` (uniform 64 trials × 12 roots) |
| Treatment | `4` |

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `depth2_objective=spread`, `depth2_transition=legacy`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Distinct from:** M-1005 partial CRN; M-1007 `threat_min_top4`; M-1006 `score_exch`; M-1004 antithetic racks; closed allocators/BAI; Macondo seeds **20301395–20301434** (consumed).

## Local court

**Fixtures (12):** 100910007 … 100910117 (step 10).

**Generation:** `Game.new(seed=fixture_seed)` + **4** greedy plies; decision with bag ≥ 7.

**Search seed:** `fixture_seed ^ 0x1009A000`. Held-out regret: 32 racks via `diagnostic_shared_trial_racks` with `fixture_seed ^ 0x1009B000`.

**Forbidden families:** 100110xxx–100810xxx, 9981xxxx, 9971xxxx, official consumed Macondo blocks.

## Prospective gates (no post-hoc changes)

**Correctness:** focused M-1009 pytest pass; repeatable actions; `simulations==768`, no fallback, no cap hit; control visits uniform 64×12; treatment non-uniform top-4 visits on ≥6/12 positions.

**Effect:** action change ≥3/12; mean held-out spread regret reduction ≥0.25.

**Cost:** root wall geomean ratio ≤1.35; worst ≤2.0; CPU geomean descriptive.

**Disposition:** any fail → NO ADVANCE (no source rollback required — existing opt-in knob only); pass → retain opt-in pending external evaluation; no champion default.

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1009_depth2_trial_rebalance_top4_screen.py -q
.\.venv\Scripts\python.exe scripts/m1009_depth2_trial_rebalance_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1009_depth2_trial_rebalance_top4_local_screen.py --execute --overwrite
```

## Artifacts

Runner `mitsake/scripts/m1009_depth2_trial_rebalance_top4_local_screen.py`; tests `mitsake/tests/test_m1009_depth2_trial_rebalance_top4_screen.py`; results `M-1009_profile.json` / `.md`, closeout `M-1009_depth2_trial_rebalance_top4_closeout.md`.