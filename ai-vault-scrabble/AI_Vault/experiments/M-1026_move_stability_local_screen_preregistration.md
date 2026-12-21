# M-1026 — `move_stability` vs `flat` clock (fresh cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1026_move_stability_local_screen_closeout.md`; profile `M-1026_profile.json`. **No** engine hunks. **No** Macondo / official seeds.

## Distinctness

See `M-1026_source_selection_analysis.md`. **Not** M-1022–M-1025 inner-eval family.

## Arms

| Arm | `search_clock_policy` |
| --- | --- |
| Control | `flat` |
| Treatment | `move_stability` |

**Shared court (EX-277 / serial 12×64 spread):** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=6000.0`, `depth2_inner_eval=score`, `equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `opponent_rack_model=uniform`, `pair_trial_samples=false`, one worker, `SCRABBLE_ENGINE=rust`, exact endgame threshold 6.

## Fixtures (12)

**102610007, 102610017, …, 102610117** — `Game.new(seed)` + **4** greedy plies; bag ≥ **7** at decision.

**Search seed:** `fixture_seed ^ 0x1026A000`. **Held-out regret:** 32 racks, `fixture_seed ^ 0x1026B000`, diagnostic `legacy` transition (score-inner oracle).

**Forbidden:** all prior M-10xx fixture families through **102510xxx**, **9971xxxx**, **9981xxxx**, official Macondo seeds.

## Prospective gates

**Correctness**

1. M-1026 focused pytest **pass** (no `--execute` in CI).
2. Repeatable paired actions per position/arm.
3. Control each arm: `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false`.
4. Treatment each arm: `depth2_trials_fallback_depth1 == 0` (simulation count may be **< 768** when stability stops early).
5. Stability **activation** on **≥ 6 / 12** positions: treatment `move_stability_early_stop` **or** `simulations` strictly less than control **or** `move_stability_leader_changes > 0`.

**Effect**

6. Root action differs **≥ 3 / 12**.
7. Mean held-out spread regret reduction **≥ 0.25**.

**Cost**

8. Root wall geomean ratio (treatment/control) **≤ 1.35**; worst **≤ 2.0**; CPU geomean descriptive.

**Failure:** **NO ADVANCE**; **no** scoped revert (no engine hunks). **Pass:** retain opt-in; no default; external only under separate prereg (**20301475+**).

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1026_move_stability_screen.py -q
.\.venv\Scripts\python.exe scripts/m1026_move_stability_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1026_move_stability_local_screen.py --execute --overwrite
```

## Artifacts

- Runner: `mitsake/scripts/m1026_move_stability_local_screen.py`
- Tests: `mitsake/tests/test_m1026_move_stability_screen.py`
- Results: `experiments/M-1026_profile.json`, `M-1026_profile.md`, closeout `M-1026_move_stability_local_screen_closeout.md`