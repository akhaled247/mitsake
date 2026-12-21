# M-1001 — depth-2 pessimistic immediate-backup objective (local seedless screen)

**Status:** PREREGISTERED **before** any M-1001 `SearchAgent.choose` or profile write. No Macondo, no official seeds, no champion/default change.

## Motivation (costly real play; not a validation cohort)

- **M-995** (`M-995_m966_costly_position_diagnostic.json`): post-hoc ranking of worst M-966 game losses; **no** per-turn boards (M-966 prereg omitted turn JSONL). Confirms catastrophic spreads; does **not** supply positions for tuning.
- **M-996** turn diagnostic: descriptive two-ply negative intervals (weak Mitsake play + strong Macondo reply pattern). **Do not** use M-996 captured boards/racks/seeds **20301075–20301094** as this route’s court.
- **M-997** closed **NO ADVANCE** at **depth 1** (held-out backup proxy failed effect/cost gates; depth-1 wiring **reverted**). Rust **depth-2** `imm_backup` machinery remains (EX-256 / `search.rs`).

**Hypothesis:** on the preregistered EX-256 depth-2 exploration court, `depth2_objective=imm_backup` changes root actions versus `spread` on **fresh** greedy midbag fixtures without unacceptable root-decision wall versus control.

## Mechanism (source-backed; no new algorithm this cycle unless wiring gap found)

| Arm | Setting |
| --- | --- |
| Control | `depth2_objective=spread` |
| Treatment | `depth2_objective=imm_backup` |
| Shared court | `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=6000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_transition=legacy`, one worker, `SCRABBLE_ENGINE=rust` |

Source: EX-256 / `mitsake/scrabble_native/src/search.rs` (`imm_backup_trial_value`, `imm_backup_response_value`); `agents.py` preregistered court guard for `imm_backup`.

**Distinct from:** M-998/M-1000 `score_exch` Macondo routes (integrity-stopped); M-997 depth-1 screen; M-996 trial-count scaling; M-951 29-state bag-empty cohort.

## Local court

**Fixtures (12):** 100110007, 100110017, 100110027, 100110037, 100110047, 100110057, 100110067, 100110077, 100110087, 100110097, 100110107, 100110117.

**Position generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies (both seats greedy); decision at current player with **bag ≥ 7** where possible.

**Search seed per position:** `fixture_seed ^ SEARCH_RNG_XOR` with `SEARCH_RNG_XOR = 0x1001A000` (recorded in profile).

**Forbidden cohorts (must not appear as fixture seeds):** 9971xxxx, 9981xxxx, 996*, M-951 bag-empty public states, official blocks **20301075–20301394** and retired Macondo blocks.

## Prospective gates

**Correctness**

1. Focused EX-256 imm_backup pytest nodes **pass**.
2. Each position: two consecutive paired runs produce identical control and treatment action digests.

**Effect (local; not Macondo strength)**

3. Treatment reports `imm_backup_active` on **≥ 6 / 12** positions.
4. Root action differs on **≥ 3 / 12** positions (treatment vs control).

**Cost**

5. Geometric-mean paired treatment/control root-decision wall ratio **≤ 1.35**.
6. Worst single-position wall ratio **≤ 2.0**.

**Disposition:** any fail → **NO ADVANCE**; no default change; record metrics in `M-1001_profile.json` / `M-1001_profile.md`. Pass → retain opt-in only; external Macondo requires a **new** prospective route after context-deadline integrity is resolved.

## Artifacts

- Runner: `mitsake/scripts/m1001_depth2_imm_backup_local_screen.py` (`--validate-only` / `--execute`).
- Results: `experiments/M-1001_profile.json`, `M-1001_profile.md`.