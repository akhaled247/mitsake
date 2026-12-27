# Opening-geometry independent continuation diagnostic (2026-12-27)

**Status: preregistered before execution; development diagnostic; no official
seeds or engine changes.**

## Question

The M1476 opening-geometry horizon (`opening_geometry.py --horizon`) found
that equal-score/same-physical-leave sibling placements reduced the opponent's
best static-equity reply by 0.647 points and increased our next static-equity
value by only 0.048 points (net +0.694 static points/switch-fold). Does that
opening-geometry advantage persist under a **different continuation policy**
on an **untouched fresh local deal set**?

## Fresh deals and frozen selection

- Generate 60 fresh local NWL23/WESPA opening racks from `Game.new` seeds
  starting `148700001` (empty board, no moves or outcomes read); if a seed's
  opening rack has no legal play (seed `148700013`, observed before any
  continuation value), skip it and continue to the next seed until 60 valid
  legal-opening roots exist. For each valid root, run the default champion `SearchAgent` opening decision (6x4, depth-1,
  equity pool, max-score reply, legacy utility, guard on, 2,000 ms cap) and
  verify its chosen placement is in the native top-six equity support with
  matching immediate score.
- Define same-score/same-physical-leave siblings within that top-six support
  (transposes accepted as siblings only for support/where native probes agree;
  all candidate placement keys are retained). Use the same cross-fit split by
  donor index parity as the M1476 horizon: train on one fold of other-deal
  opening racks, evaluate held-out fold donors, and reverse folds. Freeze all
  switch choices before evaluation; no outcome labels exist.
- Donor hands are the other fresh deals' opening racks under the same physical
  availability rule as the M1476 horizon; refills enumerate every labeled
  subset of the compatible refill donor rack of size equal to the number of
  played tiles, with exactly `comb(7, k)` weights.

## Different continuation B

Replace the static-equity continuation with deterministic **greedy
maximum-score** play:
- Opponent replies to the chosen or alternative opening board using
  `native_best_play` (maximum immediate play score; pass/no play = 0).
- Our next turn chooses `native_best_play` (maximum immediate score, no leave
  value) after the opponent reply and enumerated refill; no KLV2 leave value
  enters continuation B.
- Missing/no-play branches are counted separately and weighted with zero
  score; any physical-availability, identity, pairing, or scope assertion
  failure stops the diagnostic.

## Endpoints and decision rule

- For each switch fold, four held-out compatible donor pairs are used, and
  unchanged fold decisions contribute implicit zero per-deal values. Report
  sums divided by `8 * 60 = 480` (120 fold decisions x 4 donors), separately:
  `opponent_greedy_score_saved` (old board reply score minus alternative board
  reply score), `own_greedy_score_gain` (alternative's next max-score value
  minus old's), and `net_greedy` (their sum). Report paired-donor count, refill
  count, own evaluation count and missing/pass mass, plus per-deal descriptive
  standard error.
- Switch choice was frozen before any continuation-B value is computed.
  Reject/forget the result if any scope/identity/pairing check fails.
- **Continuation decision:** pursue opening-geometry deployment only if mean
  opponent greedy-score saved >0 and mean net greedy >0 on this fresh cohort;
  otherwise stop defense-only opening-geometry work. No official match,
  default change, engine edit, or strength claim follows from this diagnostic.
