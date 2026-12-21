# M-1029 — depth-2 `reply_eval=max_equity` vs `max_score` (fresh cohort local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** / **SCOPED REVERT** (2026-12-13). Closeout `M-1029_depth2_reply_eval_max_equity_closeout.md`; profile `M-1029_profile.json`.

## Distinctness audit

| Mechanism | Verdict |
| --- | --- |
| M-1018 `depth2_inner_eval=static_equity_reply` | **Excluded** — Macondo static-equity inner ply; reverted; not `reply_eval` |
| M-1025 `depth2_inner_eval=static_equity` | **Excluded** — both plies + horizon charge; closed |
| M-1022–M-1024 / M-1007 top-4 inner extremum family | **Excluded** — `depth2_inner_eval` tie-break policies |
| EX-036 / EX-102 depth-1 `reply_eval=max_equity` games | **Excluded** — depth-1 court; prefix reject; not 12×64 spread |
| M-1028 exchange posterior | **Excluded** — feasibility failed; not authorized |
| Retune **102820xxx** or belief posteriors | **Forbidden** |

**Selected mechanism:** opponent **reply modeling** at the SearchAgent `reply_eval` knob on serial **12×64** spread court.

**Source gap:** depth-1 `reply_eval=max_equity` scores `equity(our) − equity(reply)` (`agents.py`). Depth-2 native opponent reply ply historically used KLV `generate_plays_best` even when `reply_eval=max_score` (greedy score intended per EX-017 docs). M-1029 wires **`opponent_reply_max_score`** for control (`reply_eval=max_score` → `generate_plays_topk_score` k=1) versus treatment (`reply_eval=max_equity` → equity-best `generate_plays_best`). Own counter ply and `depth2_inner_eval=score` unchanged.

**Not** a repeat of closed inner-eval or exchange-inference routes.

## Arms

| Arm | `reply_eval` | Native opponent reply (ply 0) |
| --- | --- | --- |
| Control | `max_score` | max immediate score |
| Treatment | `max_equity` | max KLV equity |

**Shared court:** serial `12×64`, `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, no fallback/cap, `equity_score_union`, `depth2_inner_eval=score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

## Fixtures (12)

**102910007, 102910017, …, 102910117** — `Game.new(seed)` + **4** greedy plies; bag ≥ **7** at decision.

**Search seed:** `fixture_seed ^ 0x1029A000`. **Held-out regret:** 32 racks, `fixture_seed ^ 0x1029B000`, diagnostic `legacy` transition (score-inner oracle).

**Forbidden:** all **100110xxx–102810xxx** cohort families, official Macondo seeds.

## Prospective gates

**Correctness**

1. M-1029 focused pytest **pass** (no `--execute` in CI).
2. Repeatable paired actions per position/arm.
3. `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false` every arm.
4. Treatment candidate-mean vectors differ from control on **≥ 6 / 12** positions.

**Effect**

5. Root action differs **≥ 3 / 12**.
6. Mean held-out spread regret reduction **≥ 0.25**.

**Cost**

7. Root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**; CPU geomean descriptive.

**Failure:** **NO ADVANCE**; scoped revert of M-1029 `opponent_reply_max_score` / `reply_eval` depth-2 hunks only. **Pass:** retain opt-in wiring; no default; Macondo only under separate prereg (**20301475+** unchanged).

## Commands

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1029_depth2_reply_eval_max_equity_screen.py -q
.\.venv\Scripts\python.exe scripts/m1029_depth2_reply_eval_max_equity_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1029_depth2_reply_eval_max_equity_local_screen.py --execute --overwrite
```

## Artifacts

- Runner: `mitsake/scripts/m1029_depth2_reply_eval_max_equity_local_screen.py`
- Tests: `mitsake/tests/test_m1029_depth2_reply_eval_max_equity_screen.py`
- Results: `experiments/M-1029_profile.json`, `M-1029_profile.md`, closeout after execute.