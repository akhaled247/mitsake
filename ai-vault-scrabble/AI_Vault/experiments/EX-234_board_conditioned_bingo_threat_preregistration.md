# EX-234 preregistration: candidate-board-conditioned bingo strata

## Hypothesis

Uniform opponent-rack trials can miss the small set of racks that allow a legal bingo on a particular post-candidate board. A board-conditioned, probability-weighted stratified estimator will represent those tactical replies in every candidate's eight trials, reducing error in candidate comparisons without changing the rollout payoff.

## Single primary intervention

Add opt-in `search_depth2_rack_sampling=board_bingo_stratified` to the frozen EX-182 Rust depth-2 court. For each root candidate, after applying that move, derive the set of unique physical seven-tile opponent rack multisets for which the current NWL23 board and cross constraints permit at least one legal bingo using all seven rack tiles. Include seven-letter plays and eight-letter plays that use one existing board tile. Blank substitutions are represented as physical blanks, and duplicate rack multisets are counted once even if several plays are available.

Compute the bingo-class probability from the public unseen tile counts (the opponent-rack-plus-bag pool after excluding known tiles) with the exact multivariate hypergeometric mass already used by the legal-state bingo sampler. For each candidate, take four of the eight opponent-rack trials from the board-feasible bingo class and four from its complement; combine their mean rollout values as `p * bingo_mean + (1-p) * non_bingo_mean`. The trial payoff remains the existing rollout score/spread, with no added bingo premium. If the bingo class has probability 0 or 1, use all eight trials in the sole supported class. Preserve the EX-182 legacy transition, uniform trial allocator, max-score reply, spread objective, score guard, and exact-endgame threshold 6. Keep `search_depth2_allocator=uniform`; EX-233 progressive widening is not part of this intervention.

This is candidate-board-conditioned stratification. Do not use the global EX-226 bingo rack class as a substitute. Do not add posterior weighting, alter the sampler's conditional distribution, alter the trial payoff, tune any new weights, or change any other court parameter. Report per-candidate class mass, stratum support/empty fallbacks, four/four sample counts, cap hits, and elapsed time. The estimator must be checked against exhaustive tiny-bag enumeration and against the ordinary uniform estimator on a toy case where the exact expectation is known.

## Court and seeds

- Opponent: `macondo-simming` (NWL23 ladder rung 13)
- Base court: EX-182 Rust depth 2, 1200 ms, 12 candidates, 8 trials, `equity_score_union`, `max_score`, `legacy`, `spread`, `uniform` root allocator, exact threshold 6, score-sacrifice guard enabled.
- Screen: five games, seeds `20264231`-`20264235`.
- Confirm: twenty games on seeds `20264231`-`20264250` if the screen is not crushed.
- Diagnostic guardrail: five games vs `macondo-hasty-cgp`, seeds `20264251`-`20264255`.
- The seed blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before code.

## Gates

- Crushed screen: mean spread `<= -40` or score rate `<= 0.15`; do not run a confirm if crushed.
- Significant win: confirm mean spread `>= +8` and 95% CI lower `> 0`.
- Significant loss: confirm mean `<= -8` and 95% CI upper `< 0`; continue improving on rung 13.
- Otherwise ambiguous; do not advance.
- The five-game screen cannot clear a rung. Do not reuse seeds or retune after seeing a result.
- Run the pre-change and post-change full pytest gates, native release build, focused estimator tests, and Rust tests before panels. No pytest may overlap a Macondo strength panel. Do not weaken quality floors.
- Replay all completed panel games with the exact EX-234 flag. Record panel/replay divergence, candidate bingo-class mass, support fallbacks, cap hits, exact-endgame diagnostics, and 3-5 loss patterns.

## Provenance

Mechanism source: González Romero, Alquézar Mancho, and Ramírez Flores, [*Heuri: A Scrabble Playing Engine Using a Probability-Based Heuristic*](https://upcommons.upc.edu/bitstreams/0b2684a7-a1da-4e17-a795-43da2f8e5f47/download), ICGA Journal 44(4), 2022. The authors condition bingo-rack value on a board-feasibility indicator. Mitsake's implementation will derive its own rack signatures from its own trie and board legality code. The publication is all-rights-reserved; no source, lexicon data, or rack table will be copied.
