# M873 preregistration: exact active information gain for opponent-style contexts

**Primary family:** Belief state / opponent-style inference. **Tier:** seedless Tier 1 mathematical mechanism check. **Status:** no Scrabble game positions, game seeds, or strength data.

## Hypothesis

Given a finite model of latent opponent style, hidden-rack particles, and style/rack-conditioned actions, selecting contexts by mutual information `I(style; observed action | public context)` will reduce exact expected held-out style log loss versus a lower-information or uninformative context. The posterior must marginalize hidden rack uncertainty, not reveal the rack. A separate exhaustive oracle will verify the identity and rankings.

This does not retest action-likelihood design, rack posterior formulas, temperature tuning, or M840 episodes. It tests only active selection of observation contexts by information gain. The later Scrabble transfer must use discovery-only context selection, held-out contexts, matched random controls, and M872's guard in every game-producing path.

## Frozen finite fixture

Use two styles, two hidden rack states, two actions, equal style/rack priors, and exactly normalized likelihood rows:

- Informative context: style 0 chooses action A with probabilities `(0.9, 0.7)` across the two rack states; style 1 chooses A with `(0.1, 0.3)`; complementary probabilities go to B.
- Null context: both styles have the same rack-conditioned action rows, so information about style is exactly zero.
- Confounded control: style likelihoods differ only when rack is fixed; after marginalizing the declared rack prior, the oracle determines whether any style information remains. The algorithm must not silently condition on the true rack.

The implementation computes exact mutual information, posterior style probabilities after an action, and expected log loss under a finite generator. A separately written test oracle enumerates `(style, rack, action)` masses directly.

## Primary criteria

1. All input distributions validate and normalize; invalid, negative, nonfinite, empty, or misaligned distributions reject.
2. Computed MI matches the independent exhaustive oracle within `1e-12` and is zero for the null context.
3. Posterior style probabilities match the oracle for every possible action; rack is marginalized.
4. Exact expected log-loss reduction equals the information gain within `1e-12` for the matched generator/inference model; no arbitrary epsilon clipping may change the value.
5. Deterministic context selection ranks the informative fixture above the null fixture and resolves equal scores lexicographically.

Any failure falsifies the isolated implementation; stop and preserve it. No repair/replay under M873-v01. A pass validates finite-model arithmetic and selection only, not reachable Scrabble coverage, model calibration, rack inference, or playing strength.

## Budget and reproduction

No network, external assets, game factory, or registered game labels. Maximum 60 seconds. Freeze preregistration, isolated module, tests, and project test configuration before one focused test run. Recompute hashes first; any mismatch or test failure stops.
