# M835 Tier-1 preregistration: exact rack posterior after a public exchange

**Date:** 2026-11-22. **Primary family:** belief state, rack inference, hidden-information modeling. **Stage:** correctness-only finite-state validation. **No game data or seed reservation.**

## Hypothesis and mechanism

Given public unseen multiset `U` immediately before an opponent exchange, opponent rack size `r`, and observed exchanged multiset `E`, a finite-support exact posterior over the opponent's new rack can be computed by:

1. Draw each possible old rack multiset `R` from `U` with its hypergeometric physical-tile probability.
2. Reject `R` unless it contains `E`.
3. Under the deliberately simple policy prior, assign likelihood `1 / A(R)`, where `A(R)` is the number of distinct nonempty exchange multisets legal from `R` at the current bag count. This makes the conditional action distribution normalized per rack; physical copies with the same face are not distinct actions.
4. Return `E` to the bag, draw `|E|` tiles uniformly without replacement from `(U - R) + E`, and aggregate the resulting rack `R - E + draw`.

The predicted posterior equals the exact distribution from a separate enumerator over physical tile-instance rack worlds, distinct exchange actions, and physical redraw subsets, conditioned on observing `E`.

## Why this mechanism

M565/M566 scored play likelihoods only and explicitly excluded exchanges; M676's public transition adapter accepts only `previous_move.kind == "play"`. Exchange actions are therefore a distinct evidence channel absent from that path. M565's 17 exchanges are historical motivation, not validation data. The uniform-over-legal-exchange-multisets policy is a modeling assumption for later predictive evaluation, not a claim about Macondo's choice policy.

## Frozen Tier-1 procedure

- Implement a pure exact enumerator in a research-only module; do not connect it to a production agent or change defaults.
- Independently implement the physical-instance oracle inside the focused test module. Use five frozen miniature pools of 3–5 tile faces, physical multiplicities 0–3, rack sizes 1–4, and every exchange multiset feasible from at least one rack in each pool. Each pool has at least seven bag tiles; blank is its own face. Enumerate physical rack and redraw subsets, not just multiset transitions.
- Compare full normalized current-rack multiset distributions, not only expected composition, with exact rational arithmetic. Require exact equality, probability mass one, support conservation, and invalid-exchange rejection.
- No NWL23 lexicon, Macondo process, existing trace values, or competitive seeds are needed. Run only the named focused test module and the preflight demonstration script, with a 60-second cap.

## Primary gate and falsification

Pass only if every oracle distribution is exactly equal as a `Fraction` mapping and all conservation/normalization assertions pass. Any mismatch, order-dependent result, or invalid positive support falsifies the current implementation formulation. If the gate passes, it establishes mathematical implementation parity for the stated policy prior only. It does not establish that the policy prior describes any real opponent, that Brier improves, or that Mitsake plays stronger.

## Later predictive experiment boundary

Any real-data experiment requires its own preregistration and fresh local-only NWL23 cohort, captured opponent post-choice racks, complete transition replay, a per-game eligibility rule, equal-game-weighted composition Brier against uniform unseen tiles, and a cluster-aware uncertainty rule. The model and outcome threshold must be frozen before collection/label scoring. No M565–M570 traces may appear in the confirmation cohort. A positive Brier result would still be diagnostic, not playing-strength or promotion evidence.

## Resources and promotion

Tier 1 is bounded to finite tiny-pool cases and 60 seconds. Do not alter seed ledgers, evaluation thresholds, champion registry, search behavior, or default configuration. No code is copied from external projects.
