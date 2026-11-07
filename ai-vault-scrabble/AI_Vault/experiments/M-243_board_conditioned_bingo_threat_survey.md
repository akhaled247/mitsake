# M-243 survey: board-conditioned opponent bingo threat

## Question

Can the shallow depth-2 court stop missing rare opponent bingos by allocating its fixed reply trials according to whether each candidate move leaves the opponent a playable bingo on the resulting board?

## Primary Scrabble source

González Romero, Alquézar Mancho, and Ramírez Flores, [*Heuri: A Scrabble Playing Engine Using a Probability-Based Heuristic*](https://upcommons.upc.edu/bitstreams/0b2684a7-a1da-4e17-a795-43da2f8e5f47/download), ICGA Journal 44(4), 2022. Heuri's board-aware bingo evaluator assigns each seven-letter rack pattern a board-feasibility indicator: a pattern contributes only when it can form a legal bingo on the current board. The paper emphasizes that rack-only bingo probability overstates bingo value on closed boards. This supplies the mechanism transferred here: condition bingo support on the post-candidate board, not only on the unseen tile bag.

The paper is all-rights-reserved. This work uses the published algorithmic idea only. No source code, lexicon list, bingo table, or empirical data is copied. Mitsake will derive feasible rack signatures at runtime from its own NWL23 trie and Rust move-generation rules.

## Prior experiments and novelty boundary

- EX-226 tested bingo-stratified opponent-rack sampling using a board-agnostic set of seven-letter bingo rack patterns. Its SC-RUN was crushed; that global class is closed.
- EX-231 extended trials after a sampled seven-tile opponent bingo; it did not clear rung 13.
- EX-222/230 tested posterior and counterfactual move-choice rack inference; neither cleared.
- EX-233 progressive widening reduced the depth-2 cap-hit fraction to 0.1464 on confirm but remained ambiguous (+16.95, 95% CI [-33.07, +66.97]).

EX-234 changes the stratum itself: for each candidate's resulting board, include only unseen seven-tile rack multisets that have at least one legal seven-tile bingo placement on that board, including a seven-tile play through one existing board letter. Exact hypergeometric class mass is then computed from the remaining public tile counts. Four of each candidate's eight trials are sampled conditionally from the playable-bingo class and its complement, and the two conditional means are combined with their exact class masses. This avoids letting a low-probability but high-impact board threat disappear from a small uniform reply sample. The trial payoff remains the existing rollout result; no bingo bonus is added, so the payoff is not double-counted.

## Decision

Proceed to EX-234 as a single primary intervention, `search_depth2_rack_sampling=board_bingo_stratified`, on the frozen EX-182 court. Keep the global bingo-stratified sampler closed. If exact candidate-board rack support cannot be generated within the search clock without breaking legality or unbiased weighting, stop before any panel and document the implementation failure; do not silently fall back to the global EX-226 class.

## Next

Preregister on fresh seeds `20264231`-`20264250`, with hasty-cgp guardrail `20264251`-`20264255`. The blocks were registered before this survey and preregistration. Primary reference: [Heuri paper](https://upcommons.upc.edu/bitstreams/0b2684a7-a1da-4e17-a795-43da2f8e5f47/download). Supporting experiment history: EX-226 and EX-231 results in this vault.
