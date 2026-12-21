# M-1006 — depth-2 inner `score_exch` vs `score` at 12×64 spread court (local seedless screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `experiments/M-1006_depth2_score_exch_closeout.md`; profile `M-1006_profile.json` / `M-1006_profile.md`.

## Motivation (source-backed)

- **Pinned Macondo v0.13.9** `GenBestStaticTurn` / `Simmer.simSingleIteration` allows opponent exchanges when bag ≥ 7 and keep-leave beats the static play equity (`turnplayer/utils.go`).
- **Mitsake** production depth-2 inner reply path is play-only (`depth2_inner_eval=score`); opt-in `depth2_inner_eval=score_exch` enables `prefer_inner_exchange` in `scrabble_native/src/search.rs`.
- **M-998** phase-1 local screen (12×8, matched 5 s deadline) showed **12/12** inner-exchange activations and **4/12** root action changes versus `score`, but **no held-out spread-regret oracle** and **no Macondo strength** (phase 2 integrity stop). It does **not** adjudicate whether the mechanism improves spread ranking at the higher-power serial court used after M-1005.
- **Hypothesis:** on a fresh **12×64** serial spread court with fixed completed work, `score_exch` reduces **held-out depth-2 spread regret** versus `score` at acceptable root wall.

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `score_exch` |

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000` (no practical deadline; **no fallback** for work accounting), `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Cycle-owned code:** diagnostic `last_inner_exchange_activation_count()` (Rust thread-local counter reset per root decision, incremented when an inner exchange is applied) exposed for the local runner only. **No champion default change.**

**Distinct from:** M-1001 `imm_backup`; M-1002 movegen cache; M-1003 `equity_select`; M-1004 antithetic racks; M-1005 partial draw + CRN; M-948 cohort; closed allocator routes; M-998 fixture cohort **9981xxxx** (different court metric); Macondo / official seeds.

## Local court

**Fixtures (12):** 100610007, 100610017, 100610027, 100610037, 100610047, 100610057, 100610067, 100610077, 100610087, 100610097, 100610107, 100610117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision at current player with **bag ≥ 7**.

**Search seed per position:** `fixture_seed ^ 0x1006A000`.

**Held-out spread regret (quality; independent of search RNG):** for each position, rank **12** `equity_score_union` candidates; draw **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1006B000`. For each candidate, mean `native_diagnostic_depth2_trial_value` over the 32 racks. Regret of an action = best candidate mean − selected mean. Position regret reduction = control regret − treatment regret.

**Forbidden fixture families:** 100110xxx, 100210xxx, 100310xxx, 100410xxx, 100510xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official **20301075–20301394** and retired Macondo blocks.

**Input hashes (preflight):** local lexicon `mitsake/lexicons/nwl23.txt` SHA-256 recorded at `--validate-only`; fixture seeds must pass `seed_exclusion_errors()` in the runner.

## Prospective gates

**Correctness**

1. Focused M-1006 pytest nodes **pass** after native rebuild.
2. Each position: consecutive paired runs identical control and treatment action digests.
3. Every arm: `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false`.
4. Control inner-exchange activation count **0** on every position; treatment activation **> 0** on **≥ 6 / 12** positions (mechanism live).

**Effect (held-out spread proxy; not Macondo strength)**

5. Root action differs on **≥ 3 / 12** positions.
6. Mean held-out spread regret reduction **≥ 0.25** points (position-mean of control_regret − treatment_regret).

**Cost (wall and CPU recorded separately)**

7. Geometric-mean paired treatment/control root-decision **wall** ratio **≤ 1.35**.
8. Worst single-position **wall** ratio **≤ 2.0**.

**Disposition:** any fail → **NO ADVANCE**; scoped revert of M-1006 activation-counter hunks only; retain evidence. Pass → retain existing opt-in `score_exch` flag usage on this court; no default change.

## Artifacts

- Runner: `mitsake/scripts/m1006_depth2_score_exch_local_screen.py` (`--validate-only` / `--execute`).
- Tests: `mitsake/tests/test_m1006_depth2_score_exch_screen.py`.
- Results: `experiments/M-1006_profile.json`, `M-1006_profile.md`, closeout `M-1006_depth2_score_exch_closeout.md` on disposition.