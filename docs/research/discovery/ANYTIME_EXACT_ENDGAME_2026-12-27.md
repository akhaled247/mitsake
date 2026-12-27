# Compact anytime exact endgame exploration (2026-12-27)

**Stage:** exploration / mechanism development (local public-information
diagnostics only; no official seeds, no default change, no strength claim).

## Mechanism

A compact exact empty-bag solver (`mitsake/scrabble_native/src/fast_endgame.rs`)
replaces allocation-heavy state/action cloning with fixed-size compact states,
incremental 128-bit Zobrist keys, precomputed compact generated move scores,
history/score move ordering, a transposition table, root PVS, and deterministic
parallel root splitting up to the configured equal worker count (default 4,
bounded by `MITSAKE_SEARCH_PARALLEL_WORKERS`). Compact move generation uses the
CSR trie adjacency, boundary-only cross-mask updates, compile-time orientation
specialization, anchor/budget pruning, and single-tile-only dedup
(`568ab797`). The native compact move generator reuses lane scratch and avoids
word-string allocation. On the 16-root local 7-10 tile benchmark it still
solves 14/16 roots within 1,800 ms while total wall drops from 5.66 s to 4.89 s
and timed-out roots explore roughly 1.8x more nodes; focused 124
endgame/movegen/CLI tests remain green.
`SearchAgent(exact_endgame_anytime_tiles=14)` runs the normal depth-1 decision
first, then spends the remaining 2,000 ms decision budget (20 ms configured
reserve plus 15 ms safety margin) attempting exact bag-empty search up to that
total rack-tile count. It overrides the depth-1 action **only** when exact
search completes; otherwise it keeps the depth-1 action (no immediate-score
fallback override). Default behavior is unchanged (`0` disables the option).

## Material difference from earlier exact-endgame attempts

Prior attempts (M1335, M1336, M1406, M1407, M1411, EX-221) used the legacy
allocation-heavy solver, fixed thresholds with immediate-score timeout
fallbacks, or small fixed proof budgets. The compact solver reaches roughly
3-10x higher node throughput plus large ordering reductions, safely covers
7-10 tile bag-empty states within the remaining clock, and preserves the
champion action whenever exact search does not finish.

## Local evidence

- **Parity and correctness:** fast bounded exact search matched the legacy
  solver's exact `score_diff` on 76 archived small bag-empty states (combined
  racks 2-6) and on focused fixtures, including pass-only/six-zero fixtures.
  `mitsake/tests/test_fast_endgame_anytime.py` adds parity and SearchAgent
  override/incomplete-fallback tests. Focused endgame/movegen/CLI suite: 124
  passed.
- **Archived-state exact regret** (`ANYTIME_EXACT_REGRET_28STATES_2026-12-27.json`):
  sampled M1476/M1474 control bag-empty public states with total rack tiles
  7-10. Across 28 states where an offline exact reference and the champion
  action's exact value both completed (reference budget 6,000 ms), mean
  champion regret was **6.18 points**; candidate captured mean **5.54 points**
  (per total-tile mean: 7 tiles +11.75, 8 tiles +4.38, 9 tiles +2.14, 10 tiles
  +2.20; candidate completed 26/32 sampled roots within 1,800 ms, reference
  completed 28/32).
- **Exploratory local Macondo panel, 60 clusters, local seeds
  915410001-915410060** (`ANYTIME_EXACT_PANEL_60CLUSTER_2026-12-27.json`):
  control 0.4792 MP vs candidate 0.5167 MP; paired delta **+0.0375** (95%
  cluster-bootstrap CI **[-0.0333, +0.1125]**); spread delta **-0.79** (CI
  [-11.49, +9.98]). Exact solves per game 0.83 control vs 1.72 candidate;
  exact nodes 2,022 vs 93,293/game; mean Search game time 2,656 vs 5,525 ms
  (Macondo ~17.5 s/game). One candidate decision reached 2,007.3 ms before the
  final clock-safety adjustment; no decision exceeded the historical 2,100 ms
  audit ceiling.
- **Fresh local replication, final build (commit `98d73b44`), 60 clusters,
  local seeds 915430001-915430060**
  (`ANYTIME_EXACT_PANEL_FINAL_60CLUSTER_2026-12-27.json`): control 0.3250 MP
  vs candidate 0.3500 MP; paired delta **+0.0250** (95% CI **[-0.0417,
  +0.0917]**); spread delta **+6.57** (95% CI **[-4.00, +17.77]**). Exact
  solves/game 0.87 control vs 1.95 candidate; exact nodes 1,325 vs 67,668/game;
  mean Search game time 2,302 vs 4,741 ms; **max decision overrun 0.0 ms**.
  Both independent local panels have positive MP point estimates (pooled
  +0.0313 MP across 120 clusters) with exact-search activation and clock
  compliance; neither is a strength/adoption claim.

## Limits

Both local exploratory panels are underpowered for the observed effect size
(paired cluster intervals cross zero), and exact minimax spread is not
identical to match-point value against an imperfect Macondo opponent. No
official seed block was used and no champion default or adoption claim
follows; further confirmation would require fresh official seeds, frozen
candidate/config, audits, and matched conditions.
