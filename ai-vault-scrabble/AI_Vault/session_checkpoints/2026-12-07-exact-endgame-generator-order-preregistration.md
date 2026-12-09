---
title: Exact-endgame generator-order (internal_order=4) diagnostic screen preregistration
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame generator-order screen (preregistered; diagnostic only)

Written **before** either timed arm. No engine, test, or source edits. No games, benchmark, official seed reservation, M951 outcome analysis, or retuning. LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` stays **ACTIVE**. Next unused official seed remains **20299175**. Diagnostic Game RNG **0** is not an official benchmark seed.

This tests the existing `native_solve_exact_bounded_diagnostic` path only. It is **not** evidence for unbounded production SearchAgent exact solve without a later transfer check. It is **not** paired court, Macondo, keep/revert, or promotion. Passing does **not** change champion/defaults. Failing selects **no candidate**. Do not retune after seeing results.

## Question

On the same eight M951 bag-empty exact-eligible public states already profiled in `session_checkpoints/2026-12-07-exact-endgame-profile.*`, does existing bounded-diagnostic **internal move ordering** treatment `internal_order=4` (preserve generator order) reduce within-position median solver `elapsed_ms` versus control `internal_order=0` (history-based sort), with exact score-difference and selected legal-action parity?

## Frozen states (do not substitute)

Use **exactly** these eight predecision public states from M951 `independent_sampling` control traces (the full eligible set from the 2026-12-07 exact-endgame profile):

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

Eligibility (must reconfirm from public size fields only; must total **8**): `player == search_seat`, `agent_id == search`, `bag_count_before == 0`, combined public rack tiles `<= 6` (`EXACT_ENDGAME_TILE_THRESHOLD`). Schema mapping: `opponent_rack_size_before = rack_sizes_before[1-player] == public_view_before.opponent_rack_size`. If the reconstructed `(trace, turn_index)` set differs, or eligibility/schema/API fails, **stop** before any timed arm; keep this prereg and any partial JSONL/MD.

**Forbidden:** inspecting or writing M951 scores, winners, spreads, post-move fields, racks, boards, moves, words, or action notation. `scores_before` is passed into `_view` only because `PublicView` requires it.

## Reconstruction and API

1. Parse only predecision public keys used by `2026-12-07-exact-endgame-profile.py`.
2. Build `PublicView` with existing `scripts.m312_posterior_phase_audit._view`.
3. Build `Game` with existing `scrabble_engine.endgame.game_from_public_view` (that constructor already uses Game seed **0**). Confirm `public_view_exact_eligible` and `bag_empty_exact_eligible` (threshold **6**). Do not read `game.scores` for analysis.
4. Call existing `native_bridge.native_solve_exact_bounded_diagnostic` only. Do **not** wrap SearchAgent, unbounded `native_solve_exact`, or production `native_solve_exact_bounded`. JSONL stores metrics and parity booleans, not action text.

If the diagnostic function is missing, rejects the frozen kwargs (including `internal_order=4`), or returns an unexpected tuple/stats schema (must include `alpha_beta_cutoffs`), **FAIL closed** before timed arms (or immediately on first unexpected return); preserve this prereg and any partial artifacts.

## Arms (one knob)

Shared kwargs (frozen):

- `time_budget_ms=5000`
- `root_player=game.turn`
- `max_rack_tiles=6`
- `preserve_completed_root_action=False`
- `root_order=0`
- `streaming=False`
- `tt_action_ordering=False`
- `fallback_policy=0`
- Game/diagnostic RNG **0** (constructor seed; no official seed)

| Arm | `internal_order` | Meaning |
| --- | ---: | --- |
| Control (A) | **0** | existing diagnostic history-based internal sort |
| Treatment (B) | **4** | existing diagnostic preserve-generator-order internal listing |

All other settings equal. Reconstruct a fresh `Game` from the same `PublicView` for every call so arms do not share a mutated object.

## Design

- **Repeats:** 5 paired repeats per position (`N_REPEATS=5`).
- **Order:** alternate AB / BA across repeats: even `repeat_index` runs control then treatment; odd runs treatment then control.
- **Warmup (untimed, discarded):** load NWL23 via `get_cached_lexicon`; `native_bridge._ensure_trie(lexicon)`; one untimed diagnostic call on position 0 for **each** arm (`internal_order` 0 then 4) before any timed solve. Warm records may be flagged `warmup=true` and must not enter medians.
- **Schedule:** positions in the frozen table order; inner loop is repeats then arms in the declared AB/BA order.
- **Timed sample:** solver `elapsed_ms` from the diagnostic return is primary time; also record `perf_counter` wall around the call (descriptive). Nodes are `result.nodes`. Alpha-beta cutoff counts from diagnostic `stats`: `alpha_beta_cutoffs`.
- **Legal-action check:** in-memory placement/kind equality against `generate_plays` on the reconstructed board/rack; never write plays.
- **Fallback:** `fallback_policy=0`. A solve is a fallback/incomplete if `complete` is False or `result.exact` is False. Any such solve invalidates the screen.

Total timed solves if the screen runs to completion: **8 × 5 × 2 = 80**.

## Metrics (frozen)

**Primary:** for each position, take the median of the 5 control `elapsed_ms` values and the median of the 5 treatment `elapsed_ms` values; form the **treatment / control** ratio of those two medians. Report the **geometric mean** of those 8 position ratios.

**Uncertainty:** paired bootstrap **95% CI** on that geometric mean by resampling the **8 position-level median ratios** with replacement, `B=10000`, diagnostic `random.Random(0)` (not an official seed). CI is the 2.5th and 97.5th percentiles of bootstrap geomeans.

**Secondary (descriptive only, not gates):** the same within-position-median then geomean construction for `nodes` and `alpha_beta_cutoffs`. If any paired value is non-positive for a secondary counter, do **not** form that ratio/geomean; record `ratio_undefined=true` for that metric and report per-arm within-position medians instead. Secondary undefined ratios do not by themselves invalidate the screen.

Zero or non-positive primary `elapsed_ms` is an API/integrity failure (stop).

## Integrity (all required)

1. Every timed solve completes: `complete is True` and `result.exact is True` (no fallback).
2. Exact **score-difference** parity: control vs treatment `score_diff` equal for every paired repeat and position.
3. Selected **legal action** parity: both moves legal; control vs treatment selected action equal for every paired repeat and position.
4. Budget: 5000 ms per solve. Any incomplete solve **invalidates the entire screen**. No retuning, no retry, no extra repeats, no threshold change.
5. **80/80** timed solves recorded if the screen completes.

## Pass / no-candidate (elapsed_ms only)

Generator-order screen **passes** (diagnostic candidate-support on this bounded path only; still no promotion; still not unbounded transfer) iff **all** of:

1. Integrity holds on all 80 timed solves.
2. Geometric mean of the 8 position median `elapsed_ms` ratios **<= 0.90**.
3. Bootstrap 95% CI **upper bound < 1.0**.
4. **Worst** position median ratio **<= 1.25**.

Otherwise: **NO_CANDIDATE**. Do not retune. Do not change research criteria after seeing results.

## Artifacts

- This preregistration (frozen first).
- Raw metrics-only UTF-8 JSONL: `session_checkpoints/2026-12-07-exact-endgame-generator-order-profile.jsonl`
- Short results MD: `session_checkpoints/2026-12-07-exact-endgame-generator-order-profile.md`
- Runner (docs/helper only): `session_checkpoints/2026-12-07-exact-endgame-generator-order-profile.py`

JSONL may contain: record type, position_id, trace, turn_index, rack **sizes**, combined tiles, bag_count, arm, `internal_order`, `root_order`, `streaming`, `tt_action_ordering`, repeat_index, order, wall_ms, elapsed_ms, nodes, `alpha_beta_cutoffs`, complete, exact, parity booleans, aggregate ratios/CIs, status. **Must not** contain racks, boards, moves, words, notation, winners, spreads, or M951 game scores.

## Stop rules

- Eligibility/schema/API failure: stop; preserve this prereg and partial JSONL/MD.
- Any incomplete/fallback/parity failure: screen **INVALID** / no candidate; do not retry.
- No official seed use. No engine default change. No unbounded-production claim from this screen.

## Not in scope

Macondo, pytest, maturin, `benchmark.py`, paired engine court, seed ledger, streaming retune, MTD(f) retune, TT action-order retune, PVS root-order 13 retune, compact-key prototype, clone/GIL redesign, M-958/M-959 reuse, SearchAgent production exact path.
