# M453: Internal exact-search move ordering

## Hypothesis

M452 showed that static actor-aware score ordering at the root was inconsistent across fresh game groups (only 6/13 improved). Source inspection shows each recursive node orders actions by a history table learned from earlier cutoffs. The first visits to many internal states have no useful history entry. A static immediate-score prior may help those unvisited actions, but should retain learned cutoff history when it exists.

M453 compares four full-search internal ordering rules while keeping root order at baseline mode 0:

1. **Baseline:** history score, stable generator tie order.
2. **History then score:** learned history remains primary; when histories tie, actor-favorable immediate score breaks ties.
3. **Score then history:** actor-favorable immediate score is primary; history breaks score ties.
4. **Adversarial inversion:** history remains primary; actor-unfavorable score breaks ties.

Only action order changes. Full legal move sets, exact minimax, alpha-beta windows, transposition entries, and scoring remain unchanged. Hypothesis: one of the history-aware score priors reduces exact node count on at least 7/10 game groups with geometric mean node ratio <=.85 while preserving exact utility.

## Frozen development cohort

- Reserve ten fresh mobility-selfplay training games on seeds `20267600-20267609`, in two fixed five-game batches.
- Record public states and slate widths only. After a public privacy/integrity audit, include every bag-empty state with combined rack size <=6 and slate>=16.
- This is a development screen, not held-out confirmation. Do not open M450 positions or any test data. Do not persist selected game actions, move values, or outcomes.
- For every eligible state, run each ordering from a fresh solver table. Compare legal returns and exact utilities against mode 0. Record node count and elapsed time. Total exact-analysis cap: 900 seconds.
- Primary comparison is group-macro log node ratio; require at least seven improving groups and geometric mean ratio <=.85 to justify a new held-out confirmation. Report all state rows and arm costs. No tuning on this cohort after results.

## Falsification

If every ordering preserves exactness but neither history-aware prior meets both node gates, reject static score priors as a broad internal-ordering solution. Use the failure to motivate actual shallow/PV ordering or transposition-informed policies on another fresh cohort. No production default, M431 option, champion, or promotion gate changes.

## Source transfer

The alpha-beta ordering literature (R-63) supports testing order sensitivity, not a guaranteed Scrabble gain. Macondo's author reports iterative-deepening order and transposition-based move guidance, while ordinary killer ordering was not helpful. M453 tests only a clean in-house ordering prior. No Macondo source or learned model is copied.

## Reproduction

Freeze the collector, privacy auditor, supervisor, analyzer, this protocol, seed ledger, Rust/Python source and runtime, native extension, and NWL23 lexicon before collecting. Run the frozen supervisor, public audit, and only then the exact-order analysis.
