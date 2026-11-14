# M605 divergent perspectives and source transfer

## Independent explanations

- **First-principles:** For a finite mixture of rack hypotheses, an action has nonzero predictive probability only if at least one retained rack makes it legal. This creates a support ceiling that may be driven by the number and structural spread of particles, independently of the weights. Resampling alone reallocates existing support; a valid move kernel can add new rack states.
- **Adversarial critic:** More unique racks do not guarantee more supported observed actions. One local swap may move particles within the same play-availability region; a misspecified T4 choice model can also discard the true rack. The conditional-on-play selector omits exchanges by design, so support must be interpreted only on play turns.
- **Cross-domain transfer:** Resample-move SMC applies a target-invariant MCMC kernel after resampling to combat particle degeneracy. The transferred mechanism here is one Metropolis rack-swap proposal per particle, with the existing rack posterior as target. It must preserve physical tile constraints and the fixed public-play likelihood.
- **Algorithm-inventor alternative:** If resample-move increases unique racks but not target-action support, investigate proposals stratified by public structural features such as bingo-capable rack classes or tile-family coverage. Keep proposals independent of the held-out target action; do not make an observed action legal by conditioning directly on that label.
- **Experimental scientist:** M604's reused cohort cannot decide this question. M605 uses a fresh, fixed 40-game cohort, frozen pre-label predictions, exact legal-play action probabilities, support/runtime gates first, and likelihood analysis only if support gates pass. A support gain is a mechanism finding, not playing-strength evidence.
- **Performance engineer:** The particle update is capped at 500ms. Record elapsed time, ESS, completeness, unique particles, and fallback rates so apparent coverage gains cannot hide an unusable update cost.

## External source and transfer record

Adam Michał Ścibior, *Formally justified and modular Bayesian inference for probabilistic programs*, PhD dissertation, University of Cambridge, September 2018, Chapter 7.1, [source PDF](https://mlg.eng.cam.ac.uk/pub/pdf/Sci19.pdf). The chapter describes resample-move SMC: resample weighted particles, then apply Metropolis–Hastings transitions whose kernel preserves the current target; this composition is correct and can restore diversity. It also warns that the transition choice and computational cost matter. The dissertation's benchmarks concern probabilistic-program inference, not Scrabble, and provide no Scrabble strength result. Transfer tested here: one rack-swap MH move per particle under the public-play posterior. No source code was copied.

## Falsifiable prediction

Against the normalized T4 64-particle control, resample-move T4 with 64 particles and one proposal per particle will increase next-action support by at least 15 percentage points, reach at least 70% treatment support, and keep median update time at or below 500ms on the corrected fresh cohort. Failure distinguishes poor particle coverage from a simple duplicate-particle problem; particle uniqueness alone is not success.
