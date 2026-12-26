# M1361 preregistration — Macondo ladder rung 4

## Question

Does the current champion `SearchAgent` (Rust move generation, depth-one 6×4, score-sacrifice guard enabled) significantly beat Macondo v0.13.8 `LEVEL1_COMMON_WORD_BOT` on NWL23 under matched 2,000 ms actor clocks? HASTY and NO_LEAVE are historically cleared; the broken HASTY+endgame rung is skipped, making `macondo-level1-common` the next CGP-feasible ladder rung.

## Frozen comparison

Run 40 games as 20 fresh seat-swapped seed clusters using the existing EX-043 harness. Rules WESPA double, lexicon NWL23, four Mitsake workers, Rust backend. Mitsake cap 2,000 ms/decision with the production reserve/cooperative deadline settings. Macondo uses the v0.13.8 CGP helper `BestPlay(LEVEL1_COMMON_WORD_BOT)` and the CGP clock supplied by the harness. Record opponent decision timing when exposed, all Mitsake decision timings, and each side's total game thinking time. Exact source, native extension, helper, Macondo data, lexicon, arguments and hardware are frozen before invocation. Run an independent outcome-blind legality/replay/clock audit before opening results.

## Ladder gate

Primary outcome: mean Mitsake spread across independent seed clusters. Clear this rung only if mean spread is at least +8 points and the two-sided 95% seed-cluster bootstrap lower bound is above zero; otherwise remain at this rung. W/D/L and game-total thinking time are supporting measures. No post-result threshold changes. This panel measures the existing champion and cannot promote or change defaults. Seeds are fresh and one-shot: smoke block 20303085, main block 20303086–20303105.
