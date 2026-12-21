# M-1013 — depth-2 `static_equity` inner eval vs `score` (local seedless screen)

**Status:** **CLOSED / INTEGRITY STOP / NO INFERENCE** (2026-12-13). Unauthorized pre-execute `SearchAgent.choose` probe on fixtures **101310xxx** before registered execute; cohort retired. See `M-1013_depth2_static_equity_integrity_stop_closeout.md`. Original prereg text below is historical provenance only — **do not invoke**.

## Motivation (source-backed; not a validation cohort)

- **M-995** (`M-995_m966_costly_position_diagnostic.json`): ranks worst **game-level** spreads from M-966; **no** per-turn boards, racks, or action transcripts. It does **not** identify a specific tactical mistake or furnish tune positions.
- **M-996** turn diagnostic is descriptive only; forbidden as this route’s fixture source (`20301075–20301094` and captured boards).
- Pinned Macondo v0.13.9 SIMMING uses `GenBestStaticTurn` / top **static-equity** replies (`elite.go` → `turnplayer/utils.go`). Mitsake default inner ply is max **score** (`generate_plays_best_first_reply`). **EX-206 / M-220** wired opt-in `depth2_inner_eval=static_equity` (selection + opponent-rack horizon charge). Macondo panels under M-981/M-983/M-985+ integrity stops did **not** yield a valid strength verdict; **no** local **12×64** held-out spread-regret court exists for this knob.

**Hypothesis:** on a fresh greedy midbag cohort, `static_equity` inner evaluation changes root actions vs `score` on enough positions to improve the held-out depth-2 spread-regret proxy without unacceptable root wall versus control.

## Duplicate audit (rejected families)

| Family | Reason |
| --- | --- |
| M-1007/M-1011/M-1012 reply **top-4 scoring** (`threat_min_top4`, `spread_min_top4`, `opp_leave_min_top4`) | closed / no advance; not another reply-top-4 rule |
| EX-199 trial rebalance, EX-231 / M-1010 `bingo_quiescence_extension` | closed / duplicate |
| M-1005 partial CRN / M-1004 antithetic racks | closed distinct variance routes |
| M-1006 `score_exch`, M-998 Macondo `score_exch` | closed |
| EX-224 / `counter_search*` | closed information-set reply family |
| EX-237 `rave_rack_leave` | closed Macondo ambiguous |
| EX-215/216 `reply_topk` stochastic/uniform top-4 | closed Macondo reply distribution |
| EX-271 `rack_point_control_variate`, allocators, BAI, PEG, inference, M-961 worker throughput | matrix / prior closes |
| M-1003 `equity_select` | own-response correction only; not full static-equity inner + charge |
| M-1001 `imm_backup` objective | distinct root objective |
| Retune fixtures `101210xxx`, `101110xxx`, `100710xxx`, … | forbidden |

**This route:** existing opt-in **`depth2_inner_eval=static_equity`** vs control **`score`**; **no** new scoring rule inside top-4 reply sets.

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `static_equity` |

**Treatment behavior (existing, `scrabble_native/src/search.rs`):** opponent reply and own counter use `generate_plays_best_static_equity`; value includes opponent post-refill rack charge per M-931-corrected accounting. Root `reply_eval=max_score`, `depth2_objective=spread`, legacy transition.

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Activation integrity:** no cumulative native counters. Mechanism activation = paired **control vs treatment root action digest differs** on the position (post-`choose()` comparison only). Control must remain `score` inner eval.

## Local court

**Fixtures (12):** 101310007, 101310017, 101310027, 101310037, 101310047, 101310057, 101310067, 101310077, 101310087, 101310097, 101310107, 101310117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision at current player with **bag ≥ 7**.

**Search seed per position:** `fixture_seed ^ 0x1013A000`.

**Held-out spread regret:** rank **12** `equity_score_union` candidates; **32** shared opponent racks via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1013B000`. Regret reduction = control held-out regret − treatment held-out regret per position.

**Forbidden fixture families:** 100110xxx–101210xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official Macondo blocks **20301075–20301434** and retired blocks.

## Prospective gates

**Correctness**

1. Focused M-1013 pytest nodes **pass** (native present).
2. Each position: consecutive paired runs identical per arm action digests.
3. Every arm: `simulations == 768`, `depth2_trials_fallback_depth1 == 0`, `depth2_cap_hit == false`.
4. Mechanism active: treatment action ≠ control action on **≥ 6 / 12** positions.

**Effect (held-out spread proxy; not Macondo strength)**

5. Root action differs on **≥ 3 / 12** positions (subset of gate 4).
6. Mean held-out spread regret reduction **≥ 0.25** points (position-mean).

**Cost**

7. Root wall geomean ratio treatment/control **≤ 1.35**.
8. Worst single-position wall ratio **≤ 2.0**.
9. Root CPU geomean recorded (descriptive).

**Disposition:** any fail → **NO ADVANCE**; retain opt-in flag unchanged; **no** scoped revert required (no new engine hunks this cycle). Pass → retain opt-in; no default; external panel only under separate prereg with fresh seeds.

## Artifacts

- Runner: `mitsake/scripts/m1013_depth2_static_equity_local_screen.py` (`--validate-only` / `--execute`).
- Tests: `mitsake/tests/test_m1013_depth2_static_equity_screen.py`.
- Results: `experiments/M-1013_profile.json`, `M-1013_profile.md`, closeout `M-1013_depth2_static_equity_closeout.md` after execute.

## Commands (frozen before execute)

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m1013_depth2_static_equity_screen.py tests/test_m220_depth2_inner_equity.py::test_static_equity_depth2_smoke -q
.\.venv\Scripts\python.exe scripts/m1013_depth2_static_equity_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1013_depth2_static_equity_local_screen.py --execute
```

Single `--execute`; no `--overwrite` replay.