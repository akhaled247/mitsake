# M-1005 — native partial opponent-rack draw + common random numbers (local seedless screen)

**Status:** CLOSED **GATES_PASSED** / **RETAIN OPT-IN** (2026-12-13). Closeout `experiments/M-1005_native_partial_crn_rack_pairs_closeout.md`; profile `M-1005_profile.json` / `M-1005_profile.md`.

## Motivation (source-backed)

- **EX-015 / `pair_trial_samples`:** reuse one opponent rack per trial index across all root candidates (common random numbers) to de-noise candidate ranking (`search_sampling.paired_trial_racks`; `tests/test_paired_trial_samples.py`).
- **M-974:** uniform without-replacement partial draw avoids full-bag shuffle in Python (`rng.sample`); native serial depth-2 still uses full-pool shuffle in `sample_opponent_from_pool` (`search.rs`).
- **Hypothesis:** on a fresh **12×64** serial spread court, **treatment** = native **CRN** (`pair_trial_samples=True`) plus **partial** opponent-rack draws improves **held-out depth-2 spread regret** versus **control** (independent per-(candidate,trial) racks, full shuffle), at acceptable root wall.

## Mechanism

| Arm | `pair_trial_samples` | `search_native_partial_opponent_rack` |
| --- | --- | --- |
| Control | `false` | `false` |
| Treatment | `true` | `true` |

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000` (no practical deadline; **no fallback** for work accounting), `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, one worker, `SCRABBLE_ENGINE=rust`.

**Cycle-owned code:** opt-in `search_native_partial_opponent_rack` routes opponent uniform rack draws through CPython `Random.sample` in native search when enabled; eligibility limited to the M-1005 serial **12×64** court with `pair_trial_samples=True`. Control path unchanged.

**Distinct from:** M-974 Python-only partial draw; M-975 blocked whole-decision comparison; M-1001 `imm_backup`; M-1002 movegen cache; M-1003 `equity_select`; M-1004 antithetic rack **pairs**; Macondo/official seeds.

## Local court

**Fixtures (12):** 100510007, 100510017, 100510027, 100510037, 100510047, 100510057, 100510067, 100510077, 100510087, 100510097, 100510107, 100510117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision at current player with **bag ≥ 7**.

**Search seed per position:** `fixture_seed ^ 0x1005A000`.

**Held-out spread regret (quality; independent of search RNG):** for each position, rank **12** `equity_score_union` candidates; draw **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1005B000`. For each candidate, mean `native_diagnostic_depth2_trial_value` over the 32 racks. Regret of an action = best candidate mean − selected mean. Position regret reduction = control regret − treatment regret.

**Forbidden fixture families:** 100110xxx, 100210xxx, 100310xxx, 100410xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official **20301075–20301394** and retired Macondo blocks.

## Prospective gates

**Correctness**

1. Focused M-1005 pytest nodes **pass** after native rebuild.
2. Each position: consecutive paired runs identical control and treatment action digests.
3. Every arm: `simulations == 768` (12×64 completed depth-2 trials), `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false` (fixed completed work; no deadline fallback).

**Effect (held-out spread proxy; not Macondo strength)**

4. Root action differs on **≥ 3 / 12** positions.
5. Mean held-out spread regret reduction **≥ 0.25** points (position-mean of control_regret − treatment_regret).

**Cost (wall and CPU recorded separately)**

6. Geometric-mean paired treatment/control root-decision **wall** ratio **≤ 1.35**.
7. Worst single-position **wall** ratio **≤ 2.0**.

**Disposition:** any fail → **NO ADVANCE**; scoped revert of M-1005 partial-rack + eligibility hunks only; retain evidence. Pass → retain opt-in flags on 12×64 court only; no default change.

## Artifacts

- Runner: `mitsake/scripts/m1005_native_partial_crn_rack_pairs_local_screen.py` (`--validate-only` / `--execute`).
- Tests: `mitsake/tests/test_m1005_native_partial_crn_rack_pairs_screen.py`.
- Results: `experiments/M-1005_profile.json`, `M-1005_profile.md`, closeout on fail `M-1005_native_partial_crn_rack_pairs_closeout.md`.