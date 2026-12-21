# M-1014 — depth-2 KLV2 leave-weighted opponent-rack sampling (local seedless screen)

**Status:** **CLOSED / DUPLICATE OF EX-200** (2026-12-13). Prereg retained as audit trail only; runner/tests removed unrun; no profile, no official seeds, no strength or timing inference. See `M-1014_depth2_leave_weighted_rack_sample_closeout.md`.

## Motivation (source-backed)

- **EX-200** (`EX-200_nwl23_leave_weighted_rack_scrun_preregistration.md`): Macondo 12×8 court with `search_leave_weighted_rack_sample=0.25` vs uniform; historical SC-RUN evidence exists at **8** trials/root — **not** a local **12×64** held-out spread-regret screen.
- Native path `sample_opponent_leave_weighted` (`search.rs`): softmax weights `exp(0.25 * klv2_leave)` on sequential opponent-rack tile draws when KLV2 is loaded.
- **M-995** remains game-level loss evidence only (no turn boards). **M-1005** partial CRN changes draw **order/count**, not leave-weighted tile choice. **M-1004** antithetic pairs; **M-974** Python partial shuffle — distinct families.

## Hypothesis

On a fresh greedy midbag cohort, `leave_weighted_rack_sample=0.25` changes root actions vs `0.0` on enough positions to improve the held-out depth-2 spread-regret proxy without unacceptable root wall vs control.

## Duplicate audit (rejected)

| Family | Reason |
| --- | --- |
| M-1013 `static_equity`, M-1003 `equity_select`, M-932/M-933 `equity_charge` | equity-inner / charge routes |
| M-1005/M-1004/M-974 rack draw variants | CRN / antithetic / Python partial — not KLV2-weighted |
| M-1007–M-1012 reply `*_min_top4` | closed top-4 reply scoring family |
| EX-199 trial rebalance, EX-231 bingo quiescence, M-1006 `score_exch`, EX-224 counter_search | closed or forbidden |
| Retune cohorts **101310xxx**, **101210xxx**, … | forbidden |

## Mechanism

| Arm | `leave_weighted_rack_sample` |
| --- | --- |
| Control | **0.0** (uniform pool draws) |
| Treatment | **0.25** (EX-200 scalar; unchanged formula) |

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Activation instrumentation (M-1014):** per `choose()`, read `scrabble_native.last_leave_weighted_rack_draw_count()` **after** the call (counter reset at depth-2 entry). Treatment must show **> 0** draws on active positions; control must remain **0**.

**Preflight:** KLV2 leave table loaded (`klv2::is_loaded()`); else validate-only **fail**.

## Local court

**Fixtures (12):** 101410007, 101410017, 101410027, 101410037, 101410047, 101410057, 101410067, 101410077, 101410087, 101410097, 101410107, 101410117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1014A000`.

**Held-out spread regret:** rank **12** `equity_score_union` candidates; **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1014B000`.

**Forbidden families:** **101310xxx** (M-1013 integrity retired), **100110xxx–101210xxx**, 9981xxxx, 9971xxxx, official Macondo blocks.

## Prospective gates

**Correctness**

1. Focused M-1014 pytest **pass** (native + KLV2).
2. Consecutive paired runs per arm: identical action digests.
3. Every arm: `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false`.
4. Control leave-weighted draw count **0** all positions; treatment draw count **> 0** on **≥ 6 / 12** positions.

**Effect (held-out spread proxy; not Macondo strength)**

5. Root action differs on **≥ 3 / 12** positions.
6. Mean held-out spread regret reduction **≥ 0.25** points (position-mean).

**Cost**

7. Root wall geomean ratio treatment/control **≤ 1.35**.
8. Worst single-position wall ratio **≤ 2.0**.
9. Root CPU geomean recorded (descriptive).

**Disposition:** any fail → **NO ADVANCE**; scoped-revert **M-1014-only** instrumentation hunks (`last_leave_weighted_rack_draw_count`); retain artifacts. Pass → retain opt-in weight **0.25** pending fresh external panel under separate prereg.

## Registered commands (evaluation seeds: exact commands only)

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1014_depth2_leave_weighted_rack_sample_screen.py -q
.\.venv\Scripts\python.exe scripts/m1014_depth2_leave_weighted_rack_sample_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1014_depth2_leave_weighted_rack_sample_local_screen.py --execute --overwrite
```

Unit tests **must not** call fixture seeds **101410007–101410117**.

## Artifacts

- Runner: `mitsake/scripts/m1014_depth2_leave_weighted_rack_sample_local_screen.py`
- Tests: `mitsake/tests/test_m1014_depth2_leave_weighted_rack_sample_screen.py`
- Results: `M-1014_profile.json` / `M-1014_profile.md`, closeout `M-1014_depth2_leave_weighted_rack_sample_closeout.md`