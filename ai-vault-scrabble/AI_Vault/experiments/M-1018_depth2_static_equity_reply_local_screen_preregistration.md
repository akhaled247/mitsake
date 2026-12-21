# M-1018 — depth-2 `static_equity_reply` vs `score` (local seedless screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1018_depth2_static_equity_reply_closeout.md`; profile `M-1018_profile.json`.

## Motivation (source-backed)

Pinned Macondo v0.13.9 SIMMING inner play uses `GenBestStaticTurn` / static-equity optimized opponent moves (`elite.go` → `turnplayer/utils.go`). Mitsake default depth-2 inner ply is max **score** on both opponent reply and own response.

Full opt-in `static_equity` (both plies + opponent-rack horizon charge) was selected for **M-1013** but **never measured** (integrity stop on fixtures **101310xxx**; no inference). That route is **not** repeated here.

**Hypothesis:** a narrower Macondo-aligned integration — static-equity selection on the **opponent reply ply only**, keeping max-score own response and **no** horizon charge — changes root actions on enough fresh midbag positions to improve the held-out depth-2 spread-regret proxy without unacceptable root wall.

## Duplicate audit

| Family | Verdict |
| --- | --- |
| M-1013 full `static_equity` | integrity stop; fresh fixture block **101810xxx**; distinct knob |
| M-1007/M-1011/M-1012 top-4 reply rules | closed |
| M-1003 `equity_select` | own-response correction only |
| M-932/M-933 `equity_charge` | charge-only Macondo screens; not reply-ply static |
| M-1006 `score_exch`, allocators, CRN racks, parallel movegen | closed / retained opt-in only |
| Retune **101310xxx**, **101710xxx**, Macondo seeds **20301435–20301474** | forbidden |

## Mechanism (cycle-owned)

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `static_equity_reply` |

**Treatment behavior (new opt-in):** opponent reply uses `generate_plays_best_static_equity`; own counter uses max-score; **no** `inner_charge_opp`. Implemented via per-ply thread locals in `scrabble_native/src/search.rs`.

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Activation integrity:** no cumulative native counters. Mechanism active when paired control vs treatment **root action digest differs** per position.

## Local court

**Fixtures (12):** 101810007, 101810017, …, 101810117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1018A000`. **Held-out regret:** 32 shared racks, seed `fixture_seed ^ 0x1018B000`.

## Prospective gates

**Correctness:** M-1018 focused pytest; repeatable actions; `simulations==768`, no fallback, no cap; mechanism active on **≥ 6 / 12** positions.

**Effect:** action change **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst position **≤ 2.0**.

**Disposition:** fail → **NO ADVANCE**; scoped revert of M-1018 `static_equity_reply` hunks only. Pass → retain opt-in; no default; Macondo only under separate prereg with fresh seeds **20301475+**.

## Artifacts

- Runner: `mitsake/scripts/m1018_depth2_static_equity_reply_local_screen.py`
- Tests: `mitsake/tests/test_m1018_depth2_static_equity_reply_screen.py`
- Results: `M-1018_profile.json`, `M-1018_profile.md`, closeout after execute.