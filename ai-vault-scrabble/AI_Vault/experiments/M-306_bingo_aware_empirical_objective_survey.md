# M-306 — board-conditioned win-rate estimation

**Date:** 2026-11-06. **Rung:** 13 remains blocked. **Route:** EX-275 ambiguous with a failed confirm compute-match gate → EX-276 integrated exploration package.

## Evidence and source mechanism

EX-275's direct empirical WDL objective was directionally positive on its 20-game exploration confirm (paired treatment-control +29.65, 95% paired CI −25.21..+84.51), but treatment used 12.85% more measured search time, so the paired result is not a matched-compute estimate. The live confirm logs also show frequent opponent bingos in both arms. EX-234 previously estimated board-feasible bingo and non-bingo rack strata, but used a spread-mean payoff, eight trials at the 1,200ms EX-182 budget, and incurred substantial support-generation cost. That result was ambiguous and did not test a WDL-specific post-stratified estimator.

The Scrabble paper by González Romero, Alquézar Mancho, Ramírez Flores et al., [*Heuri: A Scrabble Playing Engine Using a Probability-Based Heuristic*](https://upcommons.upc.edu/entities/publication/376d1660-562e-42bb-90ba-c45757b3bad3), conditions bingo utility on whether a leave and current board support a bingo. EX-234 adapted the board-feasibility idea using Mitsake's own legal move generation and exact hypergeometric tile counts. In Go, Silver et al., [*Mastering the Game of Go without Human Knowledge*](https://www.nature.com/articles/nature24270), use Monte Carlo outcome statistics to guide action selection. These references motivate the combination; no external code, weights, rack tables, or lexicon data will be copied.

## Selected mechanism and estimator

The new integrated package asks whether EX-275's direct win-rate ranking improves when rollout samples deliberately cover candidate-specific board-feasible bingo racks. For a root candidate, let `p` be the exact hypergeometric probability of a uniformly drawn opponent rack that supports at least one legal bingo on the candidate's resulting board. Draw equal numbers from the bingo and complement strata, evaluate the same legacy rollout, and compute:

`p_hat = p * mean(WDL | bingo stratum) + (1 - p) * mean(WDL | non-bingo stratum)`

Each WDL sample is 1 for win, 0.5 for draw, and 0 for loss after applying the existing spread convention. This is post-stratification, not the naive fraction of wins among the deliberately oversampled strata. Mean spread breaks exact `p_hat` ties. If only one stratum is supported, use its observed rate. The control remains uniform rack draws plus mean-spread selection. Thus EX-276 evaluates one coherent exploration package against the current control, while EX-182 promotion stays unchanged.

This combination is distinct from EX-234's expected-spread stratification and EX-275's unstratified empirical WDL estimate. Risks are large bingo-support enumeration cost, cap hits, sparse-stratum fallback under interruption, and variance from only 32 samples per stratum at 64 trials. The screen must measure compute match and support completeness; a positive mean cannot override a failed compute gate.

## Source and provenance boundary

The Heuri paper is all-rights-reserved and is used only for its published mechanism. Go is a mechanism-level reference. The implementation uses existing Mitsake legal movegen, existing unseen-tile hypergeometric weights, and existing Rust rollout outputs. It will not copy Heuri, Macondo, Quackle, or Go source/data. Formal promotion requires a separate preregistered EX-182-court confirm.
