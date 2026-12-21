# M-1024 — depth-2 `own_leave_max_top4` vs `score` (fresh cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1024_depth2_own_leave_max_top4_closeout.md`; profile `M-1024_profile.json`. Engine hunks reverted post-screen. **No** Macondo / official seeds on this route.

## Distinctness audit

| Mechanism | Verdict |
| --- | --- |
| M-1023 `equity_charge` | **Excluded** — closed GATES_FAILED |
| M-1022 `spread_min_top4` (opponent ply) | **Excluded** — reverted |
| M-1012 `opp_leave_min_top4` (min opp leave on opponent ply) | **Excluded** — reverted |
| M-1007 `threat_min_top4`, M-1018 `static_equity_reply` | **Excluded** |
| M-1019 `empirical_win_prob`, M-1020 symmetric root, M-1016 parallel movegen | **Excluded** |
| M-1003 `equity_select` (static equity own ply) | **Excluded** — different selection rule |
| EX-224 `counter_search*` | **Excluded** |
| Closed allocator / trial-rebalance / rack strata families | **Excluded** |

**New mechanism:** `depth2_inner_eval=own_leave_max_top4` — on **our** depth-2 response ply only, among top-**4** **score** plays, select the play with **maximum** retained **KLV leave** (tie-break higher score). Opponent reply remains max-score. **Rack-conditioning** on the simulated own rack, not opponent-reply pessimism or spread-min counters.

**Source:** Macondo-style spread simulation terminal `own_leave − opp_leave` (gap matrix M-218 survey; `imm_backup_response_value` spread proxy in `search.rs`); leave-aware play choice among high-score lines without full static-equity inner ply (contrast M-1003/M-1018).

## Arms

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `own_leave_max_top4` |

**Shared court:** serial `12×64`, `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, no fallback/cap, `equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

## Fixtures (12)

**102410007, 102410017, …, 102410117** — `Game.new(seed)` + **4** greedy plies; bag ≥ **7** at decision.

**Search seed:** `fixture_seed ^ 0x1024A000`. **Held-out regret:** 32 racks, `fixture_seed ^ 0x1024B000`, diagnostic `legacy` transition.

**Forbidden:** all **100110xxx–102310xxx** cohort families, **9971xxxx**, **9981xxxx**, official Macondo seeds.

## Prospective gates

**Correctness**

1. M-1024 focused pytest **pass** (no `--execute` in CI).
2. Repeatable paired actions per position/arm.
3. `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false` every arm.
4. Control: `last_own_leave_max_top4_nonmax_activation_count == 0` after each `choose`.
5. Treatment: activation count **> 0** on **≥ 6 / 12** positions.

**Effect**

6. Root action differs **≥ 3 / 12**.
7. Mean held-out spread regret reduction **≥ 0.25**.

**Cost**

8. Root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**; CPU geomean descriptive.

**Failure:** **NO ADVANCE**; scoped revert M-1024-only `search.rs` / `agents.py` / `lib.rs` hunks; retain runner artifacts. **Pass:** retain opt-in only; no default; no commit unless separate external hurdle.

## Commands

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1024_depth2_own_leave_max_top4_screen.py -q
.\.venv\Scripts\python.exe scripts/m1024_depth2_own_leave_max_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1024_depth2_own_leave_max_top4_local_screen.py --execute --overwrite
```

## Artifacts

- Runner: `mitsake/scripts/m1024_depth2_own_leave_max_top4_local_screen.py`
- Tests: `mitsake/tests/test_m1024_depth2_own_leave_max_top4_screen.py`
- Results: `experiments/M-1024_profile.json`, `M-1024_profile.md`, closeout `M-1024_depth2_own_leave_max_top4_closeout.md`