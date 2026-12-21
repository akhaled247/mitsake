# M-1004 — serial depth-2 antithetic opponent-rack pairs (local seedless screen)

**Status:** CLOSED **NO ADVANCE / GATES_FAILED** (2026-12-13). Profile and closeout recorded; M-1004 eligibility hunks scoped-reverted. No Macondo, no official seeds, no champion/default change.

## Motivation (source-backed variance reduction)

- Antithetic / negatively correlated opponent-rack sampling is a standard Monte Carlo variance-reduction device when two draws share a pool without replacement (`sample_antithetic_opponent_pair` in `mitsake/scrabble_native/src/search.rs`).
- Mitsake already implements paired antithetic racks on the **frozen EX-182 12×8** serial court; EX-256-style **12×64** depth-2 screens (M-1001/M-1003) did not exercise it.
- **Hypothesis:** on a fresh midbag cohort, enabling `search_antithetic_rack_pairs` on the **12×64** serial court improves **held-out depth-2 spread regret** (better root selection at the same completed trial budget) without unacceptable root-decision wall versus control.

## Mechanism

| Arm | `search_antithetic_rack_pairs` |
| --- | --- |
| Control | `false` |
| Treatment | `true` |

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, **`rollout_depth_ms_cap=3_600_000`** (no practical deadline; **no fallback** for work accounting), `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, one worker, `SCRABBLE_ENGINE=rust`.

**Cycle-owned code:** relax serial antithetic eligibility from **8** trials only to also allow **64** trials on the same `equity_score_union` / `spread` / `legacy` serial court (`search.rs` guard + `agents.py` court guard). No change to pairing logic itself.

**Distinct from:** M-1001 `imm_backup`; M-1002 parallel movegen cache; M-1003 `equity_select`; M-974 partial Python draw; MAGPIE bag-cycle; Macondo panels.

## Local court

**Fixtures (12):** 100410007, 100410017, 100410027, 100410037, 100410047, 100410057, 100410067, 100410077, 100410087, 100410097, 100410107, 100410117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision at current player with **bag ≥ 7**.

**Search seed per position:** `fixture_seed ^ 0x1004A000` (profile).

**Held-out spread regret (quality; independent of search RNG):** for each position, rank **12** `equity_score_union` candidates; draw **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1004B000`. For each candidate, mean `native_diagnostic_depth2_trial_value` over the 32 racks. Regret of an action = best candidate mean − selected mean. Position regret reduction = control regret − treatment regret.

**Forbidden fixture families:** 100110xxx, 100210xxx, 100310xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official **20301075–20301394** and retired Macondo blocks.

## Prospective gates

**Correctness**

1. Focused M-1004 pytest nodes **pass** after native rebuild.
2. Each position: consecutive paired runs identical control and treatment action digests.
3. Every arm: `simulations == 768` (12×64 completed depth-2 trials), `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false` (fixed completed work; no deadline fallback).

**Effect (held-out spread proxy; not Macondo strength)**

4. Root action differs on **≥ 3 / 12** positions.
5. Mean held-out spread regret reduction **≥ 0.25** points (position-mean of control_regret − treatment_regret).

**Cost (wall and CPU recorded separately)**

6. Geometric-mean paired treatment/control root-decision **wall** ratio **≤ 1.35**.
7. Worst single-position **wall** ratio **≤ 2.0**.

**Disposition:** any fail → **NO ADVANCE**; scoped revert of M-1004 antithetic **64-trial eligibility** hunks only; retain evidence. Pass → retain opt-in antithetic on 12×64 court only; no default change.

## Artifacts

- Runner: `mitsake/scripts/m1004_depth2_antithetic_rack_pairs_local_screen.py` (`--validate-only` / `--execute`).
- Results: `experiments/M-1004_profile.json`, `M-1004_profile.md`, closeout on fail `M-1004_depth2_antithetic_rack_pairs_closeout.md`.