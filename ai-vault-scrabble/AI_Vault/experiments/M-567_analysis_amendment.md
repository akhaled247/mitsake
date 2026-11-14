# M567 analysis amendment

The original analysis freeze was created after the complete collection and before metric evaluation. Its first analyzer execution replayed the data and selected eligible states, then stopped before scoring because the T4-only refactor returned a two-element tuple while its caller expected a one-element sequence. No Brier values or treatment comparison were computed or written. The process exit code was nonzero.

Correction: return the one T4 prediction/posterior pair in the sequence shape expected by the frozen analysis loop. The registered policy, state selector, metric, threshold, bootstrap, seed cohort, source data, and analysis procedure are unchanged. The original analysis freeze is preserved. A new amendment freeze hashes the corrected analyzer and all inputs before rerun.
