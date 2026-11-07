# M-273 survey — draw-conditioned rack proposal after EX-257

Date: 2026-11-03. Rung 13 remains blocked. EX-257 completed its screen but failed the preregistered rejuvenation completion gate (11/57, 19.3%). The next package must reduce inference work while preserving the target distribution; it must not relax the promotion bar.

## EX-257 evidence

The live five-game screen averaged −2.0 (95% CI −93.3 to +89.3), but strength is not interpretable because 46 of 57 eligible updates failed to complete resample-move within 4,000 ms. Posterior inference consumed 219.9 seconds, mean measured Mitsake compute was 8,399 ms per decision, and depth-2 cap hits were 83.9%. A single swap per resampled particle attempted 4,449 proposals and accepted 1,789; unique rack count averaged 72 before and 54 after the move. The expensive transition also produced only a modest ESS change (82.7 to 93.2). EX-257's reserved controls and confirms are retired.

## External mechanism

Doucet, de Freitas, Murphy, and Russell describe sequential Monte Carlo proposals that condition on the newest evidence. They note that a prior proposal ignores the latest observation and can waste particles in low-likelihood regions; their variance-minimizing proposal incorporates that evidence ([*Rao-Blackwellised Particle Filtering for Dynamic Bayesian Networks*, 2000](https://people.eecs.berkeley.edu/~pabbeel/cs287-fa12/optreadings/DoucetdeFreitasMurphyRussell_RaoBlackwellizedParticleFilters.pdf), especially the importance-distribution discussion around Proposition 3).

## Scrabble transfer

The old rack `R` is drawn from prior unseen tiles `U`; own refill multiset `A` is then drawn from the residual pool `U−R`; opponent play tiles `P` must be included in `R`. Instead of drawing `R` conditioned only on `P` and rejecting/weighting racks by `P(A|U−R)`, sample directly from the exact physical multiset distribution proportional to:

`product_t C(U_t, R_t) * product_t C(U_t - R_t, A_t)`

subject to `P ⊆ R` and exact tile counts. The current `_conditional_hypergeom_draw` dynamic program already has a `followup_draw` term that can sample this joint draw mass. Since the known own draw is incorporated in the proposal, particle weights need only use the unchanged EX-222 public-action likelihood at temperature 6.0. Systematic resampling then forms the current opponent rack by drawing its refill from the residual bag. No Metropolis-Hastings swap is used.

This is an exact evidence-conditioned proposal for the known draw, not an approximation to or sharpening of the action model. It is distinct from EX-257's prior-proposal plus resample-move kernel, EX-243/244's persistent guided SMC, and EX-222's proposal that did not condition the old-rack draw on the known own refill.

## EX-258 hypothesis and gates

Preregister one package: 128 exact draw-conditioned rack particles, unchanged action likelihood and temperature, systematic importance resampling, 3,000 ms inference ceiling inside a 6,000 ms total decision allowance, with measured inference time subtracted from the Rust rollout cap. Compare against the spread-mean control at the same 6,000 ms / 64-trial exploration budget. Record posterior ESS, particle count, zero-support rate, inference time, full-update rate, actual total compute, opponent compute, cap hits, and score/spread.

Correctness gates must compare exact tiny-bag conditional rack probabilities against exhaustive enumeration, verify duplicate tiles/blanks and both draw sequences, check exact tile conservation and public-only information, and confirm that conditional-proposal importance weights reduce to the fixed action likelihood up to a state-independent normalizer. Stop on any transition mismatch. Treatment continues only if at least 90% of eligible observed-play updates return 128 valid particles within the deadline and the screen is not clearly harmful; then run the registered matched control. Exploration confirms remain discovery evidence and cannot promote.

## Provenance

The sampler is an original application of evidence-conditioned importance sampling. No source code or data tables are copied. Primary reference: Doucet et al., [paper PDF](https://people.eecs.berkeley.edu/~pabbeel/cs287-fa12/optreadings/DoucetdeFreitasMurphyRussell_RaoBlackwellizedParticleFilters.pdf).
