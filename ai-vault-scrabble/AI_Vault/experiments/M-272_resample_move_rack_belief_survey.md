# M-272 survey — resample-move rack belief for EX-257

Date: 2026-11-03. Rung 13 remains blocked. Purpose: choose a new exploration package after EX-256's harmful two-game early stop.

## Evidence and closed paths

- EX-222's one-step observed-play posterior was legal and public-only, but its 256 particles stayed diffuse (mean ESS about 140/256) and its 20-game confirm was ambiguous at +5.2 (95% CI -28.5 to +38.9). Do not retune its likelihood temperature.
- EX-230's hard counterfactual choice filter was crushed. EX-243's persistent SMC lost ancestor support and mostly fell back to uniform. EX-244's action-conditioned proposal still exhausted support after several observations. Do not repeat their posterior likelihoods, support thresholds, or guided refill as the primary intervention.
- EX-256's implicit minimax backup was stopped after two live losses (-22, -170). It is closed; no control or confirm ran.

## External mechanisms

Richards and Amir's Scrabble opponent model separates a hypergeometric rack/leave prior from a public-action likelihood, then updates beliefs as observed plays arrive ([IJCAI 2007 paper](https://www.ijcai.org/Proceedings/07/Papers/239.pdf)). It confirms that rack inference can condition on the letters used in a public play, but the simple best-static-play model and one-step likelihood have already been exercised in EX-222/230.

Bard and Bowling model dynamic poker opponents with recursive particle filtering over hidden state; their paper also evaluates Rao-Blackwellized filtering for joint state and behavior inference ([AAAI 2007 paper](https://poker.cs.ualberta.ca/publications/AAAI07-om.pdf)). The relevant transfer is state rejuvenation when hidden-state particles lose diversity, not poker's action model.

Gilks and Berzuini's resample-move filter interleaves resampling with MCMC moves that preserve the current posterior target, addressing particle degeneration in dynamic models ([JRSS-B 2001 paper](https://academic.oup.com/jrsssb/article/63/1/127/7083331)). This differs from simply increasing EX-243/244's particle count: each proposal must preserve the exact Scrabble tile transition and use a Metropolis-Hastings ratio for the same fixed public-action likelihood.

## Proposed transfer

The next package is a bounded resample-move sampler for the public-action-conditioned opponent rack belief. Keep EX-222's likelihood definition and temperature exactly fixed. Model the chronology explicitly: the opponent's old rack is dealt from `previous_view.unseen`; our observed refill draw is drawn from the residual bag while that rack is held; then the opponent plays the observed tile multiset and draws from the remaining bag.

For old rack multiset `R`, unseen pool `U`, observed own draw `A`, and observed opponent play `P`, sample the prior conditional on `P` being playable. Weight each support-valid rack by exact joint physical probability `P(A | U-R)` and existing action likelihood `P(observed play | R)`. This replaces the EX-222 sampler's `P + remainder` proposal, which sampled the old-rack remainder from a pool after removing the own draw and therefore did not explicitly condition the old-rack prior on that observed draw.

After systematic resampling, apply one symmetric one-tile swap per particle between the non-played leave `R-P` and its residual bag. Reject swaps that break played-tile support, known-own-draw support, rack size, bag size, or tile accounting. Accept with the Metropolis-Hastings ratio for the exact target: rack multiset probability from `U`, own-draw probability from the residual bag, the unchanged EX-222 action likelihood, and the forward/reverse proposal probabilities. Then draw the opponent refill from the remaining physical bag and form its current rack. This repairs chronology and rejuvenates duplicate posterior particles; it changes no likelihood temperature, play-choice model, or hard support threshold.

The integrated hypothesis is that the exact joint draw likelihood plus posterior-invariant moves can recover effective support without sharpening the likelihood. EX-222 spent about 4.05 seconds per posterior update on 256 particles (846.4 seconds over 209 updates). To stay within the expanded 6,000 ms per-decision allowance while leaving compute for rollouts, use 128 initial particles, one tile-swap proposal per resampled particle, and a 4,000 ms inference deadline; reduce the depth-2 rollout cap by the measured inference time. These components are frozen as one hypothesis, not tuned separately on panel outcomes. The panel must report ESS, unique-rack count, acceptance rate, move count, fallback reasons, inference time, and total search compute so a strength result can be distinguished from a compute-for-strength tradeoff.

## Risk and gates

The action likelihood may remain diffuse; MCMC can improve particle diversity but cannot create information absent from public actions. Tile-swap proposals may mix slowly across blank/duplicate classes. The 4,000 ms inference deadline limits this overhead, but can make the rejuvenation inactive. Tiny-bag exhaustive tests must verify the proposal and acceptance ratio against exact posterior frequencies; full physical tile conservation and public-only information are mandatory. A screen cannot promote a rung; formal promotion remains on the frozen EX-182 court.

No source, code, or data tables are copied. The transfer is an original Rust/Python implementation of the published resample-move principle.
