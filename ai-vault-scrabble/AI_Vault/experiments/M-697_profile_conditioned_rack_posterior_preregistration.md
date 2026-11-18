# M697 preregistration: profile-conditioned hidden-rack posterior

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, and hidden-information modeling (family streak 1 after M696 Data). **Secondary:** Opponent action or reply policy. **Status:** preregistered before implementation or new local state generation; amendments 01 and 02 were filed before any seed use.

**Controlling policy support:** Amendment 01 supersedes the original T4/T6-T4 policy pair. The active, distinguishable types are equity-softmax T4 and equity-softmax T8, equal prior. This correction avoids a degenerate cohort in which both original types were T4 at the registered bag sizes 1-3. No implementation, seed, or state was used before the correction.

## Research question and causal hypothesis

When an observed opponent action is compatible with multiple hidden racks, but the opponent's action style is also uncertain, does maintaining the joint posterior over rack and style improve hidden-rack composition calibration relative to conditioning every rack on the fixed T4 action model?

For a public state `s`, candidate opponent rack `r`, policy type `z`, and observed action `a`, the treatment is

`P(r,z | s,a) ∝ P(r | public unseen pool) P(z) P(a | s,r,z)`.

The two frozen policy types are the M632/M696 action models: (1) fixed equity softmax T4 and (2) phase equity softmax T6 at bag count >=10, T4 below 10. The prior over policy type is 1/2 each. These parameters are imported unchanged; none are fit or chosen using M696 turns. This is a controlled model-calibration experiment, not a claim that these models describe Macondo or that calibrated racks improve playing strength. M696 traces, labels, metrics and outcomes are excluded from every M697 data split.

**Causal mechanism:** integrating uncertainty over both the physical rack assignment and policy type should avoid applying an action likelihood that is sharp under the wrong type. The joint dependence must be retained until rack marginalization; independently averaging rack and style marginals before the action update is not equivalent.

## Arms and exact transition

- **Treatment:** equal-prior Bayesian joint rack/style posterior under the frozen two-policy set. For each enumerated physical rack, calculate the complete legal-action probability under both types; update joint weights, then marginalize style to obtain tile-type probabilities for the hidden rack.
- **Primary baseline:** same exact physical rack prior and observed action, but fixed equity softmax T4 likelihood.
- **Secondary reference:** uniform physical rack prior without action conditioning; and an oracle posterior given the known generated policy type.
- Candidate rack probabilities use the full public unseen multiset and multivariate hypergeometric physical-subset weights, not a post-play residual-pool approximation. Actions are sampled only from the actual generated acting rack. The acting rack and policy type remain hidden to the predictor and are released only after prediction artifacts are frozen.
- Exclude exchanges, passes, nonterminal playout settlements, and states outside the registered support. Replay and tile-conservation audits occur before scoring.

## Data generation and split

Generate new local NWL23 RandomAgent source games; select public states with a seven-tile hidden acting rack, bag count 1-3, and 4-40 legal plays. From each selected public state and its physical unseen pool, generate paired synthetic opponent actions using the two frozen policy types on the same hidden rack, with fixed common random numbers for categorical action sampling. This creates known-style controlled observations without reusing actual M696/Macondo actions. Each public state is a cluster; the paired policy observations are never treated as independent samples.

- Development: 40 eligible source-game states, balanced across bag counts 1, 2, and 3 where feasible.
- Heldout: 60 eligible states from a disjoint source-seed block with the same quotas.
- Each split gets at most 500 fresh local source-game seeds; the entire block is retired after one attempt, including unused IDs. Freeze collector, policy sampler, public state selection, and implementation before seed invocation. Do not reserve or invoke seeds until Tier 1 and the full source freeze pass.
- No Macondo seeds or external-game data are required or authorized by this registration. Any later Macondo or strength study requires a separate preregistration.

## Outcomes and decision criteria

The primary outcome is paired treatment-minus-T4 normalized tile-composition Brier score, averaged within source state and then equally across heldout states; negative favors the joint posterior. Use a two-sided 95% percentile bootstrap with 20,000 replicates, resampling whole source-state clusters, fixed bootstrap seed 69720261117. Also report per-type deltas, log score, calibration by tile support, posterior style entropy, and the oracle gap descriptively.

- Minimum coverage: >=30 eligible heldout states, >=10 per bag count, >=15 distinct source games per split, all with paired policy actions; any miss is infeasible/inconclusive.
- **Predictive calibration pass:** heldout Brier gain <= -0.00001 and 95% bootstrap upper endpoint <0, with no policy-type stratum mean worse than T4 by more than +0.00010.
- **Evidence against useful gain:** heldout 95% lower endpoint > -0.00001, with coverage and integrity gates passed.
- Otherwise inconclusive. Development is a feasibility gate only; no threshold, model, prior, policy, or sample selection may be revised from development outcomes.
- **Runtime gate:** every posterior update <=2,000ms, at least 90% <=1,200ms, and all candidate moves legal. Exceeding a hard cap stops before heldout scoring and retires the cohort.

## Correctness and protocol gates

1. Exhaustively compare a standalone finite joint-posterior oracle with independent physical-subset enumeration on hand-calculated worlds. Check normalized joint/marginal probabilities, impossible-action handling, duplicated tile multiplicities, and that correlation is preserved.
2. Verify each policy action distribution is finite, normalized over complete legal support, and can only select a move legal for the generated rack. Verify source randomness and common-random-number pairing are reproducible.
3. Freeze current repository state: Python environment/native extension, lexicon, exact generator/collector/predictor/scorer, policy formulas, source-seed blocks, and all input hashes.
4. Collect public states and actions with labels sealed; freeze and hash all prediction output before releasing rack/style labels.
5. Replay each state/action independently; verify public unseen conservation, actual rack membership, legal action identity, seed split, no cross-split game, and no hidden-label fields in predictor inputs.
6. Analyze once. Any implementation or schema failure after labels are released retires that split; no post hoc repair or replacement cohort under this registration.

## Falsification and limits

If heldout Brier gain is too small to clear the registered practical threshold or its interval includes that threshold, the joint profile posterior has not shown useful calibration benefit in this controlled two-policy distribution. A failure may reflect poor profile coverage, policy misspecification, or action likelihoods that reveal little rack information; report each separately. Passing supports only this constructed generator/model family. It does not establish real-opponent calibration, decision value, Macondo strength, or production readiness. No champion, default, EX-182, benchmark, or ladder gate changes.

## Prior work and provenance

M697 extends rather than reimplements the existing `PersistentRackState.style_log_posterior`, which currently represents a fixed vector of scalar leave coefficients. M615's three-type online predictor missed its development advancement threshold; M642's leave-weighted rack posterior was inconclusive; M676's exact low-bag update failed its hard tail-latency cap. The new mechanism varies the action-policy family jointly with rack hypotheses and tests a controlled known-type generator before any real-opponent use. Source references and limitations are documented in `M-696_post_disposition_three_family_slate.md`. No external code is copied.
