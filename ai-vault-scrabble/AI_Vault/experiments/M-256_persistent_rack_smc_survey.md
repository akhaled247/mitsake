# M-256 survey: persistent opponent-rack particle filtering

## Motivation

EX-242's shared information-set tree was crushed at the five-game exploration screen. EX-222's one-step observed-play posterior had also failed to clear, but its mean ESS of about 140/256 did not concentrate strongly. The current posterior implementation reconstructs the opponent rack from only the most recent observed play on each decision; it does not carry evidence across the game. This survey tests a distinct hidden-information mechanism: a sequential particle filter that propagates rack hypotheses through the full public game history.

## Mechanism

Richards and Amir's Scrabble opponent model explicitly separates a distribution over opponent racks from a model of opponent move selection, and uses move observations to bias simulation racks. Their paper reports empirical benefit for that information source, while also describing its inference as a simplified Bayesian approximation. [Richards & Amir (2007), *Opponent Modeling in Scrabble*](https://ijcai.org/proceedings/2007/239).

Sequential Monte Carlo methods carry weighted particles forward as new observations arrive. Resampling replaces low-weight particles with copies of higher-weight hypotheses; systematic resampling is a low-variance implementation. A resample-move step can apply a target-invariant MCMC transition to combat sample impoverishment. See Doucet, Godsill, and Andrieu (2000), [*On Sequential Monte Carlo Sampling Methods for Bayesian Filtering*](https://doi.org/10.1109/78.857623), and Gilks and Berzuini (2001), [*Following a Moving Target—Monte Carlo Inference for Dynamic Bayesian Models*](https://doi.org/10.1111/1467-9868.00280).

For Scrabble, each particle carries a current hidden rack hypothesis. The public unseen multiset, the agent's known rack transition, observed opponent tiles, and bag counts define legal particle transitions. The probability of the agent's known draw is conditioned on the particle-specific residual bag; an observed opponent play then supplies a likelihood for the old rack, played tiles leave that rack, and its residual bag supplies the opponent's refill. Repeated updates preserve constraints and evidence from earlier turns. The same likelihood function and temperature used by EX-222 are held fixed; the intervention is persistent sequential propagation and resampling, not likelihood/temperature tuning.

## EX-243 package and limits

EX-243 will initialize 256 hidden-rack particles uniformly from public unseen tiles at the agent's first decision, then retain and propagate them across opponent turns. For each observed play, condition each particle on the agent's known draw using the hypergeometric probability from its residual bag; particles unable to contain the opponent's played tiles receive zero weight; compatible particles are reweighted by the existing EX-222 static-equity softmax likelihood at its fixed temperature 6, then advanced through exact tile-removal and refill counts. Systematic resampling restores 256 equally weighted particles when ESS falls below 128. If the opponent passes/exchanges and the hidden returned tiles cannot be recovered from public history, or if fewer than 16 valid hypotheses remain or public tile accounting fails, use the existing uniform-rack fallback and report it. The existing Rust depth-2 simulator consumes this weighted rack set; all other search behavior is held at the EX-182 class.

The package does not use EX-230's hard top-three/15-point support filter, retune EX-222's likelihood, or change EX-223's win-probability conversion. It is default-off. The key correctness risks are tile-count conservation across alternating known and hidden draws, preserving blank identities, no private-information leakage, and posterior dependence on earlier observations. Online likelihood products can degenerate; ESS, valid-particle count, resampling count, and fallback rate must be logged.

## Provenance and license

Only the published methods are adapted. No source code, Quackle data, Macondo data, or GPL material is copied. The Scrabble paper is cited for the inference target; the SMC papers motivate the sequential update and resampling method. Implementation is an original Rust/Python rewrite.
