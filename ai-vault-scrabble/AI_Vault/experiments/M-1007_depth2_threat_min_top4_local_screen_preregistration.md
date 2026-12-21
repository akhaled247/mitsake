# M-1007 — depth-2 opponent threat-min top-4 reply vs max-score (local seedless screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `experiments/M-1007_depth2_threat_min_top4_closeout.md`; profile `M-1007_profile.json` / `M-1007_profile.md`.

## Motivation (source-backed)

- **M-948** shared-public reply diagnostic: in at least one held-out state the production max-score path ignored board-risk structure (opponent max-score reply threat differed materially between candidate plays). Gap matrix queues reply-value / opponent-threat modeling before widening roots (`docs/plan/mitsake-integration-efficiency-gap-matrix.md` post-M916 note).
- Mitsake depth-2 inner opponent reply at `depth2_inner_eval=score` is **single-move max immediate score** (`generate_plays_best_first_reply`).
- **Hypothesis:** within the opponent’s top-**4** score replies, selecting the reply that **minimizes** our **best static-equity** counter (one-ply threat proxy) improves **held-out depth-2 spread regret** on a serial **12×64** court at acceptable root wall.

## Mechanism (cycle-owned)

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `threat_min_top4` |

**Treatment behavior (new opt-in, `scrabble_native/src/search.rs`):** on opponent reply ply only, enumerate top-4 plays by score; score each candidate reply by our rack’s best static-equity response on the post-reply board; **select the reply with minimum** that equity (max threat to us). Own-response ply stays max-score. No inner exchange, no equity charge, no `pair_trial_samples` change.

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000` (no practical deadline; **no fallback** for work), `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Diagnostic:** thread-local `last_threat_min_top4_activation_count` (increment when chosen reply ≠ max-score reply among top-4 set); exposed for runner only.

**Distinct from:** M-1001 `imm_backup`; M-1002 movegen cache; M-1003 `equity_select`; M-1004 antithetic racks; M-1005 partial CRN racks; M-1006 `score_exch`; M-948 cohort; `counter_search*`; `equity_charge` / M-932/M-933; `minimax_regret` Python root policy; closed allocators; Macondo / official seeds.

## Local court

**Fixtures (12):** 100710007, 100710017, 100710027, 100710037, 100710047, 100710057, 100710067, 100710077, 100710087, 100710097, 100710107, 100710117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision at current player with **bag ≥ 7**.

**Search seed per position:** `fixture_seed ^ 0x1007A000`.

**Held-out spread regret:** rank **12** `equity_score_union` candidates; **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1007B000`. Regret reduction = control held-out regret − treatment held-out regret per position.

**Forbidden fixture families:** 100110xxx–100610xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official **20301075–20301394** and retired Macondo blocks.

**Input hashes (preflight):** `mitsake/lexicons/nwl23.txt` SHA-256 at `--validate-only`; fixture seeds pass `seed_exclusion_errors()`.

## Prospective gates

**Correctness**

1. Focused M-1007 pytest nodes **pass** after native rebuild.
2. Each position: consecutive paired runs identical control and treatment action digests.
3. Every arm: `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false`.
4. Control threat-min activation count **0** every position; treatment activation **> 0** on **≥ 6 / 12** positions.

**Effect (held-out spread proxy; not Macondo strength)**

5. Root action differs on **≥ 3 / 12** positions.
6. Mean held-out spread regret reduction **≥ 0.25** points (position-mean).

**Cost**

7. Root wall geomean ratio treatment/control **≤ 1.35**.
8. Worst single-position wall ratio **≤ 2.0**.
9. Root CPU geomean recorded (descriptive).

**Disposition:** any fail → **NO ADVANCE**; scoped revert of M-1007 `threat_min_top4` + diagnostic counter hunks only; retain evidence. Pass → retain opt-in; no default change.

## Artifacts

- Runner: `mitsake/scripts/m1007_depth2_threat_min_top4_local_screen.py` (`--validate-only` / `--execute`).
- Tests: `mitsake/tests/test_m1007_depth2_threat_min_top4_screen.py`.
- Results: `experiments/M-1007_profile.json`, `M-1007_profile.md`, closeout `M-1007_depth2_threat_min_top4_closeout.md`.