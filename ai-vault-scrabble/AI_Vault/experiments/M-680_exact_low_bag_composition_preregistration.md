# M680 preregistration: exact low-bag rack-composition prediction

**Date:** 2026-11-16. **Primary family:** Belief state, rack inference, and hidden-information modeling (consecutive substantive streak becomes 2 after M676). **Secondary family:** Runtime/correctness infrastructure. **Status:** preregistered; no M680 seeds reserved, no Macondo cohort collected, and no new rack labels accessed.

## Question and causal mechanism

On fresh NWL23 Macondo `SIMMING_BOT` transitions with bag size 1-3, does exact finite-support integration under the existing T6/gamma=1 observed-action likelihood improve prediction of the opponent's current rack composition over the existing 64-particle T6/gamma=1 posterior and the uniform unseen-tile reference?

The treatment is an exact posterior expectation of the 27-type current-rack composition. For each possible old residual rack, weight its physical-subset prior by the exact normalized action likelihood from the M679 shared-super-rack native path. Conditional on that old rack, integrate the refill analytically: each tile type's expected refill count is `refill_count * residual_bag_count[type] / residual_bag_size`. Normalize the weighted expected counts over old-rack hypotheses. This is the same posterior composition statistic as summing over every refill multiset, while avoiding explicit refill-branch materialization. It does not change the T6 action model.

**Prediction:** exact finite-support expectation reduces normalized 27-type rack-composition Brier by at least 0.00001 versus the fixed 64-particle posterior, with a source-game clustered 95% bootstrap CI upper endpoint below zero, while meeting runtime and uniform-reference safeguards. This is prediction evidence only, not an action-selection or playing-strength claim.

M676 did not test its prediction hypothesis because its full update path exceeded the 2s local hard maximum; its labels were never collected. M679 established exact shared-super-rack likelihood parity and local likelihood speed, but did not time the full composition update. M642's high-bag gamma comparison remains closed and is not used for fitting, tuning, or data reuse. The fresh M680 result will test low-bag exact integration, not the correctness of every likelihood-model assumption.

## Preregistered alternatives and diversity record

The post-M679 slate compared: (A) this fresh exact low-bag rack prediction (Belief); (B) observation-consistent late-bag root search (Search); and (C) score-conditioned terminal win utility (Evaluation). A was selected because M679 directly removed the prior likelihood bottleneck, allowing the untested M676 prediction claim to receive its first fresh adjudication. A is materially different from M642's gamma treatment and does not reuse its outcomes. M680 is the second consecutive substantive Belief experiment; after its disposition, the next substantive hypothesis must use a different primary family under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`.

## Tier 1: mathematical and implementation correctness

Before local feasibility collection:

1. Compare the analytic expected-composition update against the existing full exact posterior plus `normalized_tile_composition` on exhaustive tiny physical pools, including duplicate tiles, blanks, zero/nonzero played tiles, refill count zero, and nonzero refill.
2. Check probability normalization, tile/rack-size conservation, unseen-pool conservation, invalid sizes/counts, and zero-evidence rejection.
3. Compare shared-super-rack per-rack legal counts and T6 action probabilities against independent native generation on the M679 fixtures and additional deterministic fixtures. Require zero count/support mismatches and max probability delta <=1e-12.
4. Verify the exact composition vector has 27 legal tile types, finite nonnegative values, and sums to one within 1e-12.

Any failure blocks runtime or Macondo collection. Focused test/source changes and the release native extension must be frozen before local seeds are consumed.

## Tier 2: end-to-end local feasibility

Run one label-blind NWL23 RandomAgent-vs-RandomAgent cohort using fresh local seeds **6800001-6800040**. At most the first eligible transition per game is used: after an opponent play, public bag count is 1-3, and public rack/bag/tile transitions are valid. The predictor must not receive or persist the hidden rack or bag order. Time the complete exact composition update, including support enumeration, shared likelihood, and posterior expectation.

Require >=20 valid transitions, exact/native parity as in Tier 1, >=75% of complete updates <=1,200ms, and no call >2,000ms. A missing transition or game error is recorded; no replacement seeds, rerun, or threshold changes. Failure stops before external seed reservation. Retire all local seeds after the one-shot attempt.

## Tier 3: fresh predictive cohort, conditional on Tier 1/2 and source freeze

- Reserve **180 fresh complete NWL23 Macondo v0.13.9 `SIMMING_BOT` games**, one helper thread, 12-second helper context, and a 7,200-second combined collection cap, using only the then-current next seed block. Split prospectively and contiguously: first 60 games development, next 60 validation, final 60 heldout. Do not reserve seeds until all implementation, collector, replay, scorer, executable, lexicon, and analysis inputs are hash-frozen and the seed ledger is checked.
- Select at most the first eligible state per game, using public data only: after an opponent play, bag count 1-3, hidden opponent rack nonempty, and all transition fields required by both frozen updaters valid. No game score, rack label, or hidden tile order can affect selection.
- Require at least 30 distinct eligible game groups in heldout. If not met, stop before opening labels and classify the cohort infeasible; do not extend or replace it.
- Any helper panic/timeout, incomplete game, seed coverage issue, illegal observed action, replay/conservation failure, rack leakage, or freeze mismatch invalidates the one-shot cohort and retires the full seed block. No retry, replacement, pooling, or selective exclusion after labels.
- On every selected public transition, produce predictions from: (1) exact analytic composition treatment; (2) existing 64-particle T6/gamma=1 control using fixed proposal seed `game_seed*1009 + turn_index`; and (3) uniform unseen-tile composition. Keep control settings, likelihood, and particle budget unchanged. Apply the existing 500ms per-state control cap and 1,200ms exact treatment cap; a declared uniform fallback counts as an update failure, never a partial posterior.
- Freeze label-blind prediction vectors and all hashes before reading labels. Development is for integrity and coverage only; validation is a frozen pipeline check and cannot tune model parameters or criteria; heldout is scored once after prediction freeze.

## Outcome, uncertainty, and decision gates

Primary metric is the normalized 27-type rack-composition Brier on the actual hidden opponent rack after the observed play. Primary contrast is exact minus particle, equally weighted by eligible heldout game. Compute a 20,000-resample whole-game bootstrap 95% percentile interval with fixed seed 68050001. Also report exact-minus-uniform mean Brier, update/fallback fractions, mean/median/p95/max latency, old-rack support size, and exact likelihood support.

Predictive advancement requires all: >=30 heldout game groups; replay, legality, tile conservation, rack isolation, source/runtime and prediction-hash integrity; exact update <=1,200ms on >=75% of heldout states; exact fallback <=10%; exact-minus-particle mean <=-0.00001 and 95% CI upper endpoint <0; and exact-minus-uniform mean <=+0.00010. If the primary CI lower endpoint is >0 with integrity/support passing, classify evidence against exact integration on this registered low-bag domain. All other outcomes are inconclusive or infeasible according to the failed gate. No threshold/model changes after results. This is predictive evidence, not competitive strength.

## Falsifiers, confounders, and limits

The analytic treatment is falsified as an implementation if it differs from full exact refill enumeration beyond 1e-12 in a tiny oracle fixture. Runtime hypothesis fails if the local watchdog gate fails. Predictive hypothesis fails its registered useful-effect gate if the heldout CI excludes the preregistered improvement boundary; a positive lower bound is evidence against it. A passing T6 posterior can still be miscalibrated because Macondo's choice policy may differ from static-equity softmax. The 27-type composition target loses rack-order and strategic-value detail. Low-bag coverage and full-game helper stability are uncertain. No result here demonstrates that using this belief changes moves or wins games.

The principal compute confound is treatment exactness versus a stochastic 64-particle baseline; this is a prediction comparison, not a compute-matched playing-strength test. Latency and fallback gates are explicit. All data are fresh; M642/M676 labels/outcomes and prior heldout results are not reused. Do not promote or wire the treatment into defaults. A later strength test requires separate compute-matched preregistration and the authoritative ladder court.

## Divergent perspectives

- **First principles:** composition is a linear statistic of the refill posterior, so conditional expectation commutes with posterior marginalization. Enumerating refill combinations is unnecessary for this estimand. The exact likelihood can reduce finite-particle noise but cannot repair action-policy misspecification.
- **Adversarial critic:** likelihood ratios can concentrate posterior mass on racks under an incorrect T6 model; exactness may increase confident error. The uniform safeguard and heldout game groups can falsify usefulness but do not prove calibrated latent beliefs.
- **Cross-domain transfer:** Rao-Blackwellization motivates analytically integrating nuisance randomness when the target is a conditional expectation. M680 tests this algebraic reduction and finite-support Bayes update; it does not import code from another project.
- **Algorithm inventor:** collapse refill branching into its expected sufficient statistic, combine with shared-super-rack move generation, and preserve exact old-rack support weights. This is a structural reduction in belief representation rather than a larger particle budget.
- **Experimental scientist:** tiny exact full-enumeration equivalence isolates the algebra; a local full-call watchdog isolates feasibility; fresh three-split games isolate predictive transfer. Game-cluster resampling handles within-game dependence. A single heldout score prevents repeated peeking.
- **Performance engineer:** M679 measured likelihood-only latency; M680 measures full inference, including Python support enumeration and posterior aggregation. No speed claim transfers automatically from M679.

## Sources and reproduction record

Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007, https://ijcai.org/proceedings/2007/239 (Bayesian action-conditioned rack inference); Silver & Veness, *Monte-Carlo Planning in Large POMDPs*, NeurIPS 2010, https://papers.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf (particle belief approximation); Macondo v0.13.9 implementation overview, https://domino14.github.io/macondo/howitworks.html (opponent/runtime context). These references motivate existing belief mechanisms; they do not establish M680's result. No external code is copied.

Reproduction commands, hashes, results, and seed retirement will be recorded in the M680 experiment artifacts and `docs/plan/benchmark-seeds.md`. No Macondo seed reservation is authorized by this preregistration until the Tier 1/2 and freeze gates pass.
