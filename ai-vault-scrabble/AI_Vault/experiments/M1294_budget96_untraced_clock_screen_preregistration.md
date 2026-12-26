# M1294 untraced E4+S8 budget96 clock screen

**Status:** prospective seedless decision-feasibility screen. **Date:** 2026-12-21.

## Why this is a new route

M1293 stopped on a control decision with `decision_trace=True` at 2,060.824 ms, before the candidate ran. Its runner also omitted EX-043's pre-clock `_ensure_trie(lexicon)` warm-up, which production panels require before timing decisions; the first timed call therefore included one-time native trie initialization. M1294 uses that exact warm-up plus the production no-trace path on fresh opening deals and directly records native completed/fallback depth-2 trial counters. It does not reuse M1293's seed or change its stop disposition.

## Procedure

Generate eight fresh initial public NWL23 rack/board views from deterministic development seeds `12940001`-`12940008`. On every same view, run champion 6x4 depth-1 equity and historical E4+S8 budget96 (12 requested roots, 8 trials, depth 2, `equity4_score8_budget96`, 1,200 ms decision-wide depth-2 cap). Both use the same source, native build, four workers, exact-endgame threshold 6, 2,000 ms cooperative decision deadline, 20 ms reserve, and `decision_trace=False`. The eight positions are paired for cost comparison; no game continuation is played and no outcomes are available.

Record complete decision wall, legal root support, actual full depth-2 trials, depth-1 fallback trials, cap hit, selected move, and native/source/lexicon hashes. Use a separate native candidate-ranker call after timing to verify the actual distinct root count. No game W/D/L, score/spread, or strength inference.

## Falsification rule

The historical package is feasible for a later game screen only if all eight candidate decisions complete within 2,050 ms, have no depth-2 cap hit or depth-1 fallback, include at least two legal roots, and complete at least 48 full depth-2 trials each. Otherwise close it for the current production clock. A pass is only permission for a separately registered current-Macondo game screen; it is not evidence of strength. Outcomes remain irrelevant to this screen.
