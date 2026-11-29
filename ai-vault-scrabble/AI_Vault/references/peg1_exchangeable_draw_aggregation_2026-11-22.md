# M801 source transfer: exact aggregation of exchangeable final-draw worlds

## Primary sources checked (2026-11-22)

- OpenSpiel `State::ChanceOutcomes` exposes each explicit chance action with its probability, and distinguishes explicit stochastic transitions from sampled transitions: <https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/spiel.h#L3447-L3469>. This is an API/source precedent for probability-weighted chance enumeration, not evidence about Scrabble strength or an instruction to copy code. Repository branch `master` was accessed 2026-11-22; no source code copied.
- Jiang, Singh, and Lewis, “State Aggregation in Monte Carlo Tree Search,” AAAI 2014: <https://cdn.aaai.org/ojs/9066/9066-13-12594-1-2-20201228.pdf>. The paper frames stochastic branching as a search cost and studies grouping equivalent states. Its aggregation uses approximate decision-equivalence criteria; M801's proposed equivalence is stricter and should be exact by construction.

## Transfer hypothesis

At a one-tile bag state, the current PEG1 loop expands the unseen multiset into physical tile instances. For any root candidate, drawing a particular face leaves the same opponent-rack multiset and the same one-tile bag outcome regardless of which physical copy of that face was selected. The resulting `GameSnapshot` is identical. If face `t` appears `c_t` times in an unseen pool of size `N`, evaluate that exact successor once and accumulate `c_t * value(t)`, then divide by `N`. This is exact chance aggregation, not approximate state abstraction.

## Conditions and falsifiers

The proof depends on complete hidden state being determined by tile face and public state: no identity-dependent tile effects, no draw-order history used by utility, and identical transition/search parameters. Blank tiles must remain a separate face from every letter. Weighted expectation and legal root choice must match the physical-instance enumerator exactly; tile conservation and interruption behavior must remain valid. If duplicate instances can lead to distinct snapshots or weighted value parity fails, reject the implementation.

## Smallest useful experiment

On a fresh set of legal one-bag NWL23 states, compare legacy physical expansion against exact face-grouped weighted evaluation with the same evaluator, candidate support, seed, deadline, and no shared TT in either arm. Tier 1: Rust parity fixture that compares full per-candidate expected values for a multiset containing duplicates and blanks, including a no-duplicate control. Tier 2: count physical worlds, unique face groups, evaluator calls, nodes, and values on deterministic positions. Tier 3: paired six-second decision pilot, held-out seeds from the state generator, no Macondo and no strength claim. Prediction: grouped and physical mean values and selected actions are identical when both complete; recursive node work decreases according to repeated identical worlds (M799 descriptive cohorts showed 39 unique face outcomes among 56 physical outcomes across the seven states eligible for recovery, a 30.4% opportunity before further search-cost effects). A fresh cohort is required for confirmation.

## Licensing / provenance

Only the mathematical design is transferred. No OpenSpiel or AAAI paper code is copied. Source URLs and access date are retained for provenance.
