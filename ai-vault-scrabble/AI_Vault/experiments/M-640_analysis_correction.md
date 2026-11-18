# M640 pre-score analysis correction

**Date:** 2026-11-15. **Timing:** after the complete development panel passed collection and replay began, but before any candidate likelihood was evaluated or any analysis output was written.

The first one-shot scorer invocation replayed the game rows and completed the tile/rack/action integrity checks, then stopped with `NameError: name 'g' is not defined` while constructing the training-score dictionary. Python raised before invoking the likelihood function; no gamma was evaluated, no validation statistic was computed, and no JSON result was written. The process exited normally with code 1.

Correction: in a separate `m640_score_v2.py`, compute each frozen gamma's equal-game training likelihood and then select from that dictionary. All formulas, gamma candidates, tie breaks, game split, support minimums, bootstrap procedure, thresholds, source data, and collection outputs remain unchanged. Preserve the original scorer and collection freeze. Hash the correction note, corrected scorer, original collection artifacts, and all analysis inputs in `M-640_analysis_freeze.json` before scoring once. This is a scorer implementation repair; no new collection, seed, or outcome-based choice is authorized.
