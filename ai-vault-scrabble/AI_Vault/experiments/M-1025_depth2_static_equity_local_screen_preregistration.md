# M-1025 — depth-2 `static_equity` inner eval vs `score` (fresh cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1025_depth2_static_equity_closeout.md`; profile `M-1025_profile.json`. **No** engine hunks. **No** Macondo on this route.

## Distinctness audit

| Mechanism | Verdict |
| --- | --- |
| M-1024 `own_leave_max_top4`, M-1022/M-1011 `spread_min_top4`, M-1012 `opp_leave_min`, M-1007 `threat_min_top4` | **Excluded** — top-4 reply extremum family; weak root transfer |
| M-1023 `equity_charge`, M-1003 `equity_select` | **Excluded** — partial static-equity plumbing only |
| M-1018 `static_equity_reply` | **Excluded** — reply-ply-only variant; reverted |
| M-1013 `static_equity` on **101310xxx** | **Excluded** — integrity stop; **no valid profile**; **no retune** |
| EX-224 `counter_search*`, EX-215/216 `reply_topk`, EX-199 trial rebalance | **Excluded** — closed families |
| Macondo M-981–M-985 `static_equity` SIMMING panels | **Excluded** — integrity class; **not** this local court |

**Selected mechanism:** existing opt-in **`depth2_inner_eval=static_equity`** — opponent reply and own counter both use KLV2 static-equity play generation plus opponent post-refill rack charge (`search.rs`; Macondo `GenBestStaticTurn` / spread sim reference per gap matrix).

**Root leverage:** reweights **every** depth-2 trial value for **all** root candidates vs max-score inner plies — not a top-4 reply tie-break.

## Arms

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `static_equity` |

**Shared court:** serial `12×64`, `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, no fallback/cap, `equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

## Fixtures (12)

**102510007, 102510017, …, 102510117** — `Game.new(seed)` + **4** greedy plies; bag ≥ **7** at decision.

**Search seed:** `fixture_seed ^ 0x1025A000`. **Held-out regret:** 32 racks, `fixture_seed ^ 0x1025B000`, diagnostic `legacy` transition (score-inner oracle).

**Forbidden:** all **100110xxx–102410xxx** cohort families, **101310xxx**, **9971xxxx**, **9981xxxx**, official Macondo seeds.

## Prospective gates

**Correctness**

1. M-1025 focused pytest **pass** (no `--execute` in CI).
2. Repeatable paired actions per position/arm.
3. `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false` every arm.
4. Treatment candidate-mean vectors differ from control on **≥ 6 / 12** positions (both arms use `decision_trace=True` for native mean export only).

**Effect**

5. Root action differs **≥ 3 / 12**.
6. Mean held-out spread regret reduction **≥ 0.25**.

**Cost**

7. Root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**; CPU geomean descriptive.

**Failure:** **NO ADVANCE**; **no** scoped revert (no new engine hunks). **Pass:** retain opt-in; no default; external panel only under separate prereg (**20301475+**).

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1025_depth2_static_equity_screen.py -q
.\.venv\Scripts\python.exe scripts/m1025_depth2_static_equity_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1025_depth2_static_equity_local_screen.py --execute --overwrite
```

## Artifacts

- Runner: `mitsake/scripts/m1025_depth2_static_equity_local_screen.py`
- Tests: `mitsake/tests/test_m1025_depth2_static_equity_screen.py`
- Results: `experiments/M-1025_profile.json`, `M-1025_profile.md`, closeout `M-1025_depth2_static_equity_closeout.md`