---
title: Exact-endgame PVS diagnostic screen preregistration
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame PVS screen (preregistered; diagnostic only)

Written **before** either timed arm. No engine, test, or source edits. No games, benchmark, official seed reservation, or M951 outcome analysis. LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` stays **ACTIVE**. Next unused official seed remains **20299175**. Diagnostic SearchAgent RNG **0** is not an official benchmark seed.

## Question

On the same eight M951 bag-empty exact-eligible public states already profiled in `session_checkpoints/2026-12-07-exact-endgame-profile.*`, does production SearchAgent exact solve with existing PVS root order **13** reduce within-position median `exact_seconds` versus ordinary alpha-beta root order **0**, with action and score-difference parity?

This is a local diagnostic screen only. It is **not** paired court, Macondo, keep/revert, or promotion. Passing does **not** change champion/defaults. Failing selects **no candidate**.

## Frozen states (do not substitute)

Use **exactly** these eight predecision public states from M951 `independent_sampling` control traces (the full eligible set from the 2026-12-07 profile; cap-12 round-robin selected all eight):

| position_id | trace | turn_index | own_rack_size | opponent_rack_size_before | combined_rack_tiles |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | `20298092` | 22 | 2 | 1 | 3 |
| 1 | `20298093` | 22 | 3 | 2 | 5 |
| 2 | `20298094` | 22 | 2 | 1 | 3 |
| 3 | `20298095` | 24 | 1 | 2 | 3 |
| 4 | `20298104` | 24 | 2 | 1 | 3 |
| 5 | `20298107` | 20 | 4 | 2 | 6 |
| 6 | `20298109` | 24 | 4 | 2 | 6 |
| 7 | `20298110` | 20 | 4 | 2 | 6 |

Eligibility (must reconfirm from public size fields only; must total **8**): `player == search_seat`, `agent_id == search`, `bag_count_before == 0`, combined public rack tiles `<= 6` (`EXACT_ENDGAME_TILE_THRESHOLD`). Schema mapping matches the prior profile: `opponent_rack_size_before = rack_sizes_before[1-player] == public_view_before.opponent_rack_size`. If the reconstructed `(trace, turn_index)` set differs, or eligibility/schema/API fails, **stop** before any timed arm; keep this prereg and any partial JSONL.

**Forbidden:** inspecting or writing M951 scores, winners, spreads, post-move fields, racks, boards, moves, words, or action notation. `scores_before` is passed into `_view` only because `PublicView` requires it.

## Reconstruction and API

1. Parse only predecision public keys used by `2026-12-07-exact-endgame-profile.py`.
2. Build `PublicView` with existing `scripts.m312_posterior_phase_audit._view`.
3. Build `Game` with existing `scrabble_engine.endgame.game_from_public_view`. Confirm `public_view_exact_eligible` and `bag_empty_exact_eligible` (threshold **6**). Do not read `game.scores` for analysis.
4. Run **production** `SearchAgent.choose(view)` (Rust exact path). Capture solver `score_diff` and selected `Move` in memory only via a diagnostic wrap of `native_bridge.native_solve_exact` / `native_solve_exact_bounded` (no engine edit). JSONL stores parity booleans, not action text.

## Arms (one knob)

Shared production-like SearchAgent settings (same as the 2026-12-07 exact-endgame profile except the explicit 5s exact budget):

- `seed=0` (diagnostic RNG; reseed before every `choose`)
- `candidates=12`, `trials=8`, `rollout_depth=2`, `rollout_depth_ms_cap=6000`
- `candidate_pool="equity_score_union"`, `depth2_inner_eval="score"`
- `exact_endgame=True`, `exact_endgame_tile_threshold=6`
- `exact_endgame_keep_completed_action=False` (production default)
- `total_decision_deadline_ms=5000` (5s per solve; bounded exact; no retune)
- `search_decision_deadline_reserve_ms=0`
- `SCRABBLE_ENGINE=rust`

| Arm | `exact_endgame_root_order` | Meaning |
| --- | ---: | --- |
| Control (A) | **0** | ordinary alpha-beta root |
| Treatment (B) | **13** | existing PVS root path |

All other settings equal. Two `SearchAgent` instances, one per arm.

## Design

- **Repeats:** 5 paired repeats per position (`N_REPEATS=5`).
- **Order:** alternate AB / BA across repeats: even `repeat_index` runs control then treatment; odd runs treatment then control.
- **Warmup (untimed, discarded):** load NWL23 lexicon via `get_cached_lexicon`; one untimed `choose` on position 0 for **each** agent before any timed solve (extension/trie warm). Warm records may be flagged `warmup=true` and must not enter medians.
- **Schedule:** positions in the frozen table order; inner loop is repeats then arms in the declared AB/BA order.
- **Timed sample:** `perf_counter` wall around `choose`; primary time is `last_stats.exact_seconds`; nodes are `last_stats.exact_nodes`.
- **Legal-action check:** in-memory placement/kind equality against `generate_plays`; never write plays.

Total timed solves if the screen runs to completion: **8 × 5 × 2 = 80**.

## Metrics (frozen)

**Primary:** for each position, median over the 5 paired `exact_seconds` ratios `(treatment / control)` at the same `repeat_index`. Report the **geometric mean** of those 8 position medians.

**Uncertainty:** paired bootstrap **95% CI** on that geometric mean by resampling the **8 position-level median ratios** with replacement, `B=10000`, diagnostic `random.Random(0)` (not an official seed). CI is the 2.5th and 97.5th percentiles of bootstrap geomeans.

**Secondary (descriptive only, not gates):** the same within-position-median then geomean construction for wall milliseconds and `exact_nodes`.

Zero or non-positive `exact_seconds` is an API/integrity failure (stop).

## Integrity (all required)

1. Every timed solve completes: `exact_solves == 1` and `exact_endgame_fallback is False` and bounded `completed is True`.
2. Exact **score-difference** parity: control vs treatment `score_diff` equal for every paired repeat and position.
3. Selected **legal action** parity: both moves legal; control vs treatment selected action equal for every paired repeat and position.
4. Budget: 5s per solve. Any incomplete solve **invalidates the entire screen**. No retuning, no retry, no extra repeats.

## Pass / no-candidate (exact_seconds only)

PVS screen **passes** (diagnostic candidate-support only; still no promotion) iff **all** of:

1. Integrity holds on all 80 timed solves.
2. Geometric mean of the 8 position median `exact_seconds` ratios **<= 0.90**.
3. Bootstrap 95% CI **upper bound < 1.0**.
4. **No** position median ratio **> 1.25**.

Otherwise: **no candidate**. Do not change research criteria after seeing results.

## Artifacts

- This preregistration (frozen first).
- Raw metrics-only UTF-8 JSONL: `session_checkpoints/2026-12-07-exact-endgame-pvs-profile.jsonl`
- Short results MD: `session_checkpoints/2026-12-07-exact-endgame-pvs-profile.md`
- Runner (docs/helper only): `session_checkpoints/2026-12-07-exact-endgame-pvs-profile.py`

JSONL may contain: record type, position_id, trace, turn_index, rack **sizes**, combined tiles, bag_count, arm, root_order, repeat_index, order, wall_ms, exact_seconds, exact_nodes, exact_solves, fallback, completed, parity booleans, aggregate ratios/CIs, status. **Must not** contain racks, boards, moves, words, notation, winners, spreads, or M951 game scores.

## Stop rules

- Eligibility/schema/API failure: stop; preserve this prereg and partial JSONL/MD.
- Any incomplete/fallback/parity failure: screen **INVALID** / no candidate; do not retry.
- No official seed use. No engine default change.

## Not in scope

Macondo, pytest, maturin, `benchmark.py`, paired engine court, seed ledger, compact-key prototype, clone/GIL redesign, M-958/M-959 reuse.
