# M465: Independent multi-budget validation of bounded root PVS

## Hypothesis

M462/M463 showed lower cost for complete root PVS; M464 showed a bounded completion signal at 100/300ms but failed its joint development gate. M465 is an independent validation of the fixed bounded-PVS algorithm over the same three budgets, without changing null-window rules or selecting a single budget after results.

## Frozen cohort and procedure

- Collect 60 fresh mobility-policy validation games on seeds `20267705-20267764` in twelve fixed five-game batches.
- Public states/slate widths only until the privacy and eligibility audit passes. No retries/replacements.
- Eligible exact positions: bag empty, combined rack size <=6, slate >=16. Require at least 25 distinct game groups before opening the comparison.
- For every eligible position, first obtain an unbounded mode-0 exact oracle. Then compare deadline-bounded baseline mode 0 and PVS mode 13 at 100, 300, and 1,000 ms, alternating arm order across rows/budgets. Both preserve the last completed root action.
- Correctness: all returned moves legal; every completed result equals its unbounded exact oracle utility.
- Primary endpoint: per-game-group difference in completion fraction (PVS minus baseline) at each budget. Run one-sided exact sign tests over non-tied game groups, then Holm-adjust the three budget p-values. Validation passes only if at least one adjusted test favors PVS at p<.05, no budget has adjusted significant harm, and all correctness checks pass. Report group-level values, discordant groups, and interval estimates.
- Secondary: paired node ratios among completed solves, completion rates by budget, and wall time. No production-default change from this experiment alone.
- Collection cap: 3,600 seconds/batch, 14,400 seconds total. Analysis cap: 3,600 seconds.

## Falsification

If coverage is below 25 groups, close without outcome analysis. If the adjusted group-level test shows no favorable completion effect, classify the M464 completion signal as unconfirmed. Any exact/legal mismatch invalidates the implementation. Keep the three budgets and multiplicity correction unchanged.

## Continuation

A pass permits an EX-182-compatible 5-game Macondo screen comparing baseline and PVS at matched decision budgets, followed by a preregistered 20-game exploration confirm only if justified by the screen and within policy caps. It does not clear rung 13 or authorize promotion; the official significant-win court remains frozen.

## Reproduction

Freeze this preregistration, seed ledger, collector, auditor, supervisor, analyzer, Rust/Python source, native extension, runtime, and NWL23. Supervisor preflight verifies the ID-matched worker and absent outputs before launch.
