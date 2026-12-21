# M-1020 — transpose-orbit symmetric root dedup on serial 12×64 @ 1200 ms (local seedless screen)

**Status:** PREREGISTERED **before** any `SearchAgent.choose` or profile write (cohort **102010007–102010117** verified unused). No Macondo until a separate phase-2 prereg after local gates pass.

## Revision (2026-12-13) — fixture cohort unchanged, position definition corrected

The initial draft used **`Game.new(seed)` + 4 greedy plies** (midbag). That does **not** guarantee main-diagonal transpose symmetry; `search_depth2_symmetric_root_support` runs dedup only when `transpose_symmetric_board` is true, so most midbag fixtures would keep **`symmetric_board=false`** and **would not test** the M-951 **empty-board duplicate-root** bottleneck.

**Corrected fixtures:** **`Game.new(seed=fixture_seed)` with zero plies** — standard opening with empty board (always transpose-symmetric). Same fixture ID block (**102010007–102010117**); no prior `SearchAgent` invocation or `M-1020_profile.json` on this cohort.

**Activation gates** updated to match **guaranteed** symmetric-board activation (12/12), not the prior midbag ≥4/12 heuristic.

## Court vs mechanism — novelty and uncertainty

| Question | Answer |
| --- | --- |
| Is the **dedup primitive** new? | **No.** Same opt-in `search_depth2_symmetric_root_support` as **M-951–M-959 / EX-182** (`deduplicate_symmetric_root_support` after 4× union rank expansion on symmetric boards). |
| Is the **experiment** new? | **Yes, as a compute/clock court.** Prior symmetric-root Macondo/local screens used **12×8 @ 6000 ms** or stopped on integrity; none applied this primitive under **serial 12×64 @ 1200 ms** aligned with integrity-clean **v0.13.8 `macondo-level5-prob`** panels (**M-1008** / **M-1017**). |
| What bottleneck is targeted? | **Empty-board duplicate diagonal-transpose roots** in `equity_score_union` support (~5.7 redundant orbits in M-951 opening diagnosis), not midbag positions where symmetry is absent. |
| Uncertainty | Held-out **32-rack spread regret** is a local proxy, not Macondo strength. Some opening racks may yield **zero** orbit collapses even on a symmetric board (legal geometry); the orbits gate allows **≤2/12** inactive racks without failing the screen. Effect gates may pass or fail independently of whether duplicate roots were the limiting factor under **1200 ms**. |

## Mechanism-level duplicate audit

| Alias / family | Algorithmic operation | Disposition | M-1020 relation |
| --- | --- | --- | --- |
| M-951–M-959 / EX-182 | `search_depth2_symmetric_root_support`: quotient duplicate **transpose-symmetric** root placements before depth-2 trials | Macondo 12×**8** @ 6000 ms screens failed/stopped; **not** 12×64 @ 1200 ms | **Same dedup primitive**, **new court** (work budget aligned with level5-prob panels) |
| M-1005 / M-1008 / EX-015 / EX-220 | `pair_trial_samples` shared opponent rack (+ partial draw in M-1005) | CRN partial-rack **retired** for next routes; EX-220 12×8 @ 1200 crushed | **Excluded** — different operation (rack worlds, not root orbits) |
| M-1016 / M-1017 | parallel inner `generate_plays_best` | External primary **fail**; opt-in retained | **Excluded** |
| M-1018 / static_equity reply | inner reply eval substitution | **Closed / reverted** | **Excluded** |
| M-1019 / EX-275 / EX-276 | `empirical_win_prob` root objective | **Duplicate stop** | **Excluded** |
| M-1007 / M-1011 / M-1012 / EX-199 | top-4 reply overlays / trial rebalance | **Closed / failed** | **Excluded** |
| EX-224 / counter_search* | minimax counter reply tree | **Closed** | **Excluded** |
| EX-237 `rave_rack_leave` | RAVE across identical rack leaves | Macondo ambiguous | **Excluded** |
| EX-242 ISMCTS | information-set response MCTS | Treatment crushed | **Excluded** |
| leave_weighted / EX-200 | KLV2-weighted rack draw | **Duplicate / crushed** | **Excluded** |

**Conclusion:** No prior experiment applied **symmetric root orbit dedup** under the **serial 12 candidates × 64 trials × 1200 ms** rollout cap used in integrity-clean **v0.13.8 `macondo-level5-prob`** panels (M-1008 / M-1017). M-1020 is the first registered screen for that **coupled mechanism × court** on **opening symmetric** positions.

## Hypothesis (source-backed)

- **M-951 opening diagnosis:** mean ~5.7 duplicate diagonal-transpose roots among the first 12 union-ranked actions on **empty board** — wasted trial budget under a hard cap.
- **Mechanism (existing opt-in):** on boards invariant under main-diagonal transpose, expand rank support 4×, `deduplicate_symmetric_root_support`, truncate to baseline union root count — distinct legal representatives, same candidate count and allocator (`uniform`).
- **Hypothesis:** under **matched 1200 ms** caps on **opening** positions, treatment reallocates completed depth-2 work away from redundant symmetric roots toward remaining roots, improving **held-out depth-2 spread regret** vs control at acceptable wall cost.

**Not** a selector-objective change (`depth2_inner_eval` / `depth2_objective` remain `score` / `spread`).

## Arms

| Arm | `search_depth2_symmetric_root_support` |
| --- | --- |
| Control | `false` |
| Treatment | `true` |

**Shared court (M-1020):** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=**1200**`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker (`MITSAKE_SEARCH_PARALLEL_WORKERS=1`), `SCRABBLE_ENGINE=rust`.

**Cycle-owned wiring:** extend Rust + Python eligibility from legacy M-952 **12×8 @ 6000** to add M-1020 **12×64 @ 1200** only; add diagnostic thread-locals `last_symmetric_root_support_board` / `last_symmetric_root_support_orbits_removed` for the runner. Default remains off.

## Local fixtures (12)

102010007, 102010017, 102010027, 102010037, 102010047, 102010057, 102010067, 102010077, 102010087, 102010097, 102010107, 102010117.

**Generation:** `Game.new(lexicon, seed=fixture_seed)` — **zero plies** (opening decision, player 0, scores 0–0, empty board).

**Search seed:** `fixture_seed ^ 0x1020A000`.

**Held-out spread regret:** rank 12 `equity_score_union` candidates; **32** shared racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1020B000`; regret reduction = control − treatment per position.

**Forbidden:** all prior M-100x / M-101x fixture prefixes listed in runner `seed_exclusion_errors()`; official **20301435–20301474** consumed; retired SIMMING blocks.

## Prospective gates

**Correctness**

1. Focused M-1020 pytest nodes **pass** after native rebuild.
2. Each position: consecutive paired runs produce identical control and treatment action digests.
3. Every arm: selected move **legal**; record `depth2_trials_full`, `depth2_trials_fallback_depth1`, `depth2_cap_hit` (cap hits allowed under 1200 ms court).
4. Preflight / profile metadata: every fixture has **zero plies** and **empty board** (integrity of opening construction).

**Activation (symmetric opening court)**

5. Treatment reports `symmetric_board=true` on **12 / 12** positions.
6. Treatment reports `orbits_removed > 0` on **≥ 10 / 12** positions (symmetric board guaranteed; orbit collapse rack-dependent).

**Effect (held-out spread proxy; not Macondo strength)**

7. Root action differs on **≥ 3 / 12** positions.
8. Mean held-out spread regret reduction **≥ 0.25** points.

**Cost**

9. Geometric-mean paired treatment/control root-decision **wall** ratio **≤ 1.35**.
10. Worst single-position **wall** ratio **≤ 2.0**.

**Disposition:** any fail → **NO ADVANCE**; scoped revert of M-1020 eligibility + telemetry hunks only. Pass → retain opt-in on M-1020 court; phase-2 Macondo requires fresh prereg + seeds **20301475+**.

## Artifacts

- Runner: `mitsake/scripts/m1020_depth2_symmetric_root_12x64_local_screen.py`
- Tests: `mitsake/tests/test_m1020_depth2_symmetric_root_screen.py`
- Results: `M-1020_profile.json`, `M-1020_profile.md`, closeout on terminal disposition