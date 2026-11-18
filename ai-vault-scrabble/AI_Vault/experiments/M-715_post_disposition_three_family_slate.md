# M715 post-disposition three-family slate

**Date:** 2026-11-17. M715's primary family was Data/opponent characterization, following M714 Evaluation. It stopped at the registered result-serialization hard failure after the cohort froze and the first root's 1,536 values were computed transiently. No durable target metric exists; the transfer hypothesis is unadjudicated. M715 seeds/roots and the transient comparison are retired. The M715 registration forbids retry; any future investigation needs a new, substantively distinct experiment and fresh seeds.

## Independent investigations

### First-principles theorist

An additive linear action-value model has a structural limitation: every feature constant across the candidate actions at a root contributes the same offset to every predicted action and therefore cannot change that root's ranking. M714's 33 features include bag count, score difference, board occupancy, legal count, and other context-only terms, but a plain linear model cannot use them to change the relative value of score, leave, or exposure features. Scrabble move tradeoffs are plausibly phase- and board-dependent. Add a small, preregistered set of context-by-action interactions and test on fresh roots. This is a stronger architectural question than another global linear fit.

### Adversarial critic

Interactions multiply model capacity and can overfit the 40 development roots. Training targets are noisy means from only 24 worlds/action, so an apparent development fit can become a heldout regret failure. Keep the interaction list small and fixed from game mechanics, reuse only M714 development data for training, do not refit on M714 heldout or M715 data, and use new heldout roots with 128 independent common worlds/action. Compare both the additive model and static equity; fail if interaction ranking worsens the primary heldout regret or violates inference/runtime gates.

### Cross-domain researcher

Decision-focused learning research says prediction error can diverge from downstream decision regret, and robust regret methods explicitly model measurement and deployment uncertainty. Those papers motivate a future decision-loss training objective, but a first test should isolate the representation issue. A compact multiplicative feature map is a direct, low-cost way to let context change action rankings without importing an estimator that assumes logged bandit propensities. The transfer is the modeling principle only; no performance theorem applies to Scrabble.

### Algorithm inventor

Candidate A: **phase-conditioned action-value ridge** with exactly eight interactions frozen in advance: bag fraction times (immediate score, leave value, tiles played, bingo), normalized score difference times (immediate score, leave value), board occupancy fraction times exposed-premium count, and legal-count fraction times exposed-premium count. Standardize using M714 development rows only and retain fixed alpha 10.0. Train from the 40 M714 development roots; compare unchanged additive ridge, contextual ridge, and static equity on wholly fresh Random-vs-Greedy roots.

Candidate B: **public-observation MCTS with bounded native support** on fresh broad-bag roots. Share root/continuation action statistics across hidden worlds with equal public observations; use the M683 exact tiny-state oracle and parent-enforced deadlines. M683's low-bag cohort was rare and M688 runtime failed, so first isolate native generation and feasibility.

Candidate C: **paired sequential best-action identification** with common rack worlds, racing only paired root-action differences and stopping when anytime-valid bounds separate the best arm. M713 supports paired worlds descriptively; M682's exact reference was infeasible. Keep it as a compute-family option only after a cheap independent reference is demonstrated.

### Experimental scientist

Candidate A's causal contrast is the new interaction model versus the frozen additive ridge, with static equity as a fixed practical baseline. Train only on M714 development rows, but use no M714 heldout outcomes and no M715 roots, values, or transient comparisons. New roots must come from fresh Random-vs-Greedy source games; all model choices are frozen before target values are computed. Primary metric is paired per-root simple-regret difference against the same 128-world reference, followed by a root-cluster bootstrap. Development residuals do not count as evidence.

### Performance engineer

Eight products add negligible inference cost relative to 12 native action evaluations, but feature scales must be stable and zero-variance columns handled deterministically. Compute context fractions from the exact root state, retain Python/Rust top-12 order parity, and benchmark the complete model prediction before any seed reservation. No SearchAgent integration or clock changes are involved.

## Candidate slate

| Candidate | Primary family | Falsifiable mechanism | Evidence, information value, upside, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Context-by-action value interactions** | Evaluation, utility, and learned value/policy models | Eight fixed phase/board interactions let the value model alter move ranking by root context; predict lower heldout regret than the additive ridge at equal reference calls. | M714's additive model did not improve regret; its context-only terms mathematically cancel in within-root ranking. High mechanism information, moderate implementation cost, overfit risk. |
| **B. Public-observation MCTS with bounded support** | Search structure and endgame solving | Shared action statistics across hidden worlds lower finite-horizon regret against a fresh exact/strong reference. | M675 found local strategy-fusion gaps; M683 value test was infeasible due rare low-bag roots; M688 missed runtime. Very high upside and cost. |
| **C. Paired sequential action racing** | Compute allocation, sampling, and metareasoning | Confidence-guided paired sampling lowers heldout regret versus equal paired allocation under exactly matched calls. | M713 found a descriptive CRN benefit but its adaptive covariance branch collapsed to pairing; M682 exact oracle was infeasible. Moderate upside, reference and stopping-validity risk. |

## Selection

Select **Candidate A as M716**, primary family **Evaluation, utility, and learned value/policy models**. M715 did not produce a scientific result and does not support any value-model conclusion. Candidate A tests a new representation mechanism rather than another regularization or threshold variation: an additive model cannot express state-dependent tradeoffs because root-only features cancel when ranking actions. Use only M714 development examples for training, fresh source games and value streams for heldout evaluation, and preserve M714 thresholds. The implementation must include complete end-to-end schema/serialization tests before any registered seed reservation. M716 remains diagnostic and cannot promote or integrate a model.
