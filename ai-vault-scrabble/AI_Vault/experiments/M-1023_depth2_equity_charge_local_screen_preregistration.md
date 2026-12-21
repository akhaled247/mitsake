# M-1023 — depth-2 `equity_charge` vs `score` (fresh cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1023_depth2_equity_charge_closeout.md`; profile `M-1023_profile.json`. **No** Macondo / official seeds on this route.

## Motivation (source-backed)

- Macondo-style simulations charge **retained rack leave** in spread accounting after opponent reply/exchange plies (`M-931` retained-leave correction; `M-932` mechanism diagnostic).
- Mitsake production path `depth2_inner_eval=equity_charge` keeps **max-score** reply and own-response plies but subtracts opponent **pre-refill retained leave** in each trial’s spread (`search.rs` `inner_charge_opp`).
- **M-932/M-933** exercised charge on Macondo **12×8** @ 6000 ms games, not the serial **12×64** frozen midbag court used for recent local strength proxies.
- **Hypothesis:** opponent leave charging on the **12×64** spread court improves held-out depth-2 spread regret at acceptable root wall vs baseline `score`.

## Mechanism (opt-in; no new reply policy)

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `equity_charge` |

**Treatment behavior (existing production flag):** trial spread includes our leave minus opponent **retained** leave after opponent ply; no static-equity reply ply (`M-1018`), no top-4 pessimistic reply family (`spread_min` / `threat_min` / `opp_leave`).

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000` (no practical deadline; **no fallback**), `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Distinct from:** M-1022 `spread_min_top4`; M-1007 `threat_min_top4`; M-1012 `opp_leave_min_top4`; M-1018 `static_equity`; M-1019 `empirical_win_prob`; M-1020 symmetric root; M-1016 parallel inner movegen; M-1003 `equity_select`; M-1006 `score_exch`; Macondo **M-932/M-933** (different court and outcome class).

## Local court

**Fixtures (12):** 102310007, 102310017, 102310027, 102310037, 102310047, 102310057, 102310067, 102310077, 102310087, 102310097, 102310107, 102310117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision at current player with **bag ≥ 7**.

**Search seed per position:** `fixture_seed ^ 0x1023A000`.

**Held-out spread regret:** rank **12** `equity_score_union` candidates; **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1023B000`. Regret reduction = control held-out regret − treatment held-out regret per position (diagnostic `legacy` transition; independent of treatment inner eval).

**Forbidden fixture families:** 100110xxx–102210xxx cohorts, 9981xxxx, 9971xxxx, official seeds.

## Prospective gates

**Correctness**

1. Focused M-1023 pytest nodes **pass** (no `--execute` in CI tests).
2. Each position: consecutive paired runs identical control and treatment action digests.
3. Every arm: `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false`.
4. On **≥ 6 / 12** positions, treatment root `depth2_candidate_mean_values` differ from control (any candidate, tolerance `1e-4`) — mechanism exercised.

**Effect (held-out spread proxy; not Macondo strength)**

5. Root action differs on **≥ 3 / 12** positions.
6. Mean held-out spread regret reduction **≥ 0.25** points (position-mean).

**Cost**

7. Root wall geomean ratio treatment/control **≤ 1.35**.
8. Worst single-position wall ratio **≤ 2.0**.
9. Root CPU geomean recorded (descriptive).

**Disposition:** any fail → **NO ADVANCE**; scoped revert of any M-1023-only runner/test hunks; retain artifacts (no production default). Pass → **retain opt-in** only; no champion default; **no** commit unless separate external hurdle met.

## Commands

```text
.\.venv\Scripts\python.exe -m pytest tests/test_m1023_depth2_equity_charge_screen.py -q
.\.venv\Scripts\python.exe scripts/m1023_depth2_equity_charge_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1023_depth2_equity_charge_local_screen.py --execute --overwrite
```

## Artifacts

- Runner: `mitsake/scripts/m1023_depth2_equity_charge_local_screen.py`
- Tests: `mitsake/tests/test_m1023_depth2_equity_charge_screen.py`
- Results: `experiments/M-1023_profile.json`, `M-1023_profile.md`, closeout `M-1023_depth2_equity_charge_closeout.md`