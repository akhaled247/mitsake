# M1295: E4+S8 budget96 against current Macondo

**Status:** prospective development strength screen. **Date:** 2026-12-21.

## Question and arms

Does the exact E4+S8 budget96 SearchAgent package earn more terminal match points than the current champion policy against pinned Macondo Zig v1.0.8 `go auto`? Control: 6 candidates x 4 trials, depth 1, equity pool. Candidate: 12 candidates x 8 depth-2 trials, `equity4_score8_budget96`. Other SearchAgent evaluation, transition, rack sampling, exact endgame and score guard settings are identical. The fixed external opponent is unchanged across arms.

## Conditions and sample

Use the local CPU-only Macondo Zig v1.0.8 SIU `go auto` profile with `macondo-tf`, NWL23/WESPA, four workers for each engine, and 2,000 ms per-decision actor clocks. Mitsake uses production native-trie warm-up, cooperative move-generation deadline and 20 ms reserve; candidate depth-2 cap is 1,200 ms. Every arm uses 20 fresh seed clusters with two seat-swapped games per cluster, preserving engine starting racks. Same seeds/order in both arms. Seed block 20302915-20302934 is reserved before invocation. Official outcomes remain unopened until both arms complete and independent blind legality, routing, deal and clock audits pass.

Before invocation run a two-game seat-swapped seedless smoke on distinct development seed 12950001 for both arms; independently replay legal actions and check configuration, game-total telemetry, and the 2,050 ms per-decision integrity ceiling. Freeze source, binary, lexicon and dependency hashes and verify output paths are absent. Set the reserved row to INVOKED_RETIRED immediately before control starts. Any invocation failure retires the whole block; no retries, resume, replacements or interim outcome review.

## Outcomes and prospective screen gate

Primary: candidate-minus-control match points (win 1, draw 0.5, loss 0), averaged within each seat-swapped seed cluster. Supporting: W/D/L, paired cluster spread delta, both actors' actual game-total decision wall, and search work/cap/fallback diagnostics. Use 20,000 paired-cluster bootstrap resamples, fixed analysis seed 12950101, two-sided 95% percentile interval. This screen advances to an independent confirmation only if both arms pass all audits, candidate has no clock cap/fallback/forfeit, candidate mean MP delta is at least +0.05 with 95% CI lower bound above zero, and mean spread delta is nonnegative. Failure is no demonstrated advance. Neither outcome authorizes champion default or adoption changes.

## Rationale and limits

M1294 found the candidate completed 780 full depth-2 trials across eight fresh opening views, in 511 ms mean / 681 ms max, with no cap hits or fallbacks after production warm-up. This clears computational feasibility only. M1076 is contrary historical strength evidence against older Macondo Level5, and M1258 showed uniform trial multiplication spent roughly 12x time without improving results; M1295 tests a distinct root-support/depth package against current Macondo on fresh deals. Twenty clusters are a screen with limited power. Report actual game-total thinking time and make no superiority claim if the interval includes zero.
