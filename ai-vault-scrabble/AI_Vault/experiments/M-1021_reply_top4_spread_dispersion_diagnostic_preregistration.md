# M-1021 — top-4 reply spread dispersion diagnostic (seedless)

**Status:** CLOSED — diagnostic execute complete (2026-12-13). Gates **pass** → **AUTHORIZE_FUTURE_OPT_IN_PREREG**. Selection analysis: `M-1021_source_selection_analysis.md`; results `M-1021_diagnostic.json`, closeout `M-1021_closeout.md`.

## Question

On fresh midbag public positions, how often does the pessimistic **spread-min** reply among the opponent’s top-4 **score** lines differ from the max-score reply, and what is the spread-proxy gap? This bounds whether a future opt-in `spread_min_top4` implementation (distinct cohort) could activate enough to justify engineering cost.

**Not** a strength claim, keep/revert, or repeat of M-1011 execute (that route integrity-stopped before valid activation metrics).

## Forbidden

- No engine/default changes; no `SearchAgent.choose` treatment arm.
- No Macondo; no official seeds; no M-1011 fixtures **101110xxx**; no prior M-1001–M-1020 fixture families.
- No retune of M-1007/M-1012/M-1018/M-1020 mechanisms.

## Fixtures (12)

`102110007`, `102110017`, …, `102110117` — `Game.new(seed)` then **4** greedy plies; require `bag_count ≥ 7` at snapshot.

## Method (frozen before invoke)

For each fixture, rank **12** `equity_score_union` root candidates. For each candidate:

1. Enumerate opponent top-**4** score replies on the post-root board (native movegen).
2. For each reply, compute spread proxy (no bag refill between reply and counter):  
   `root_score − reply_score + best_counter_score + own_leave − opp_leave_after_reply`  
   using max-score counter on post-reply board (KLV leaves).
3. Record max-score reply proxy, spread-min reply proxy, whether placements differ, and gap `max_proxy − min_proxy`.

Pool **32** held-out opponent racks per candidate via `diagnostic_shared_trial_racks` with seed `fixture_seed ^ 0x1021B000` (same formula as local screens; **diagnostic evaluation only**, not search).

## Gates (diagnostic)

1. `--validate-only` passes (lexicon hash, seed exclusions, script hashes).
2. All 12 fixtures eligible (midbag).
3. At least **6/12** positions show ≥1 candidate with a top-4 reply **placement change** vs max-score line on ≥1 rack (activation potential).
4. Median per-candidate gap among changed cases ≥ **0.5** spread points.

**Disposition:** If gate 3–4 fail → **NO_IMPLEMENTATION_CANDIDATE** for spread-min reply family on this cohort class. Pass → authorizes a **separate** future opt-in implementation prereg (not automatic Macondo).

## Artifacts

- Runner: `mitsake/scripts/m1021_reply_top4_spread_dispersion_diagnostic.py` (`--validate-only` / `--execute`).
- Tests: `mitsake/tests/test_m1021_reply_top4_spread_dispersion_diagnostic.py` (validate-only).
- Output: `M-1021_diagnostic.json`, `M-1021_diagnostic.md`, `M-1021_closeout.md`.