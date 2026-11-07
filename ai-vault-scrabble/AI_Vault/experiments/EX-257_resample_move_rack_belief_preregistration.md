# EX-257 preregistration — resample-move public rack posterior

**Registered:** 2026-11-03 after [M-272 survey](M-272_resample_move_rack_belief_survey.md) and seed registration, before implementation or panel results.  
**Status:** preregistered; exploration only.  
**Promotion court:** frozen EX-182, unchanged.

## Hypothesis

EX-222's one-step public-play posterior was legal but diffuse at 256 particles (mean ESS 140/256). Code review found that the current sampler does not explicitly condition the old-rack prior on the known own refill draw. EX-243/244 attempted persistent particle proposals and suffered support collapse. A bounded chronology-correct resample-move kernel can weight old racks by the exact own-draw probability and the fixed action likelihood, then replace duplicated particles with distinct tile-consistent hypotheses.

## One integrated intervention

Add opt-in `search_opponent_rack_model=resample_move_observed_play` for the existing one-step public-action posterior. Keep the EX-222 move likelihood and temperature `6.0` exactly fixed. Do not use EX-243/244 persistent history, temperature tuning, or EX-230's hard top-three / within-15 choice filter.

For each observed opponent play:

1. From the previous unseen multiset `U`, draw old-rack proposals `R` conditioned on containing the observed played multiset `P`; exact multiset proposal mass is proportional to `product_t C(U_t, R_t)`. For each rack, compute the exact probability of our known refill draw `A` from residual pool `U-R`, then multiply by the unchanged EX-222 public-action likelihood `P(observed play | R)`.
2. Generate 128 initial posterior particles and normalize by the joint draw/action weights. If no support remains, fall back to uniform and record the reason.
3. Systematically resample, then attempt one symmetric one-tile swap per resampled particle between the non-played rack leave `R-P` and residual pool `U-R`. Preserve `P` and reject swaps incompatible with `A`, rack size, bag size, or tile accounting.
4. Accept each valid swap with the exact Metropolis-Hastings ratio for `product_t C(U_t,R_t) * P(A | U-R) * P(observed play | R)`, including forward/reverse proposal probabilities. After rejuvenation, draw the opponent refill from the residual physical bag and construct its current rack.
5. Complete posterior inference within 4,000 ms; subtract measured inference time from the 6,000 ms total decision budget before setting the depth-2 rollout cap. On the inference deadline, use the latest valid posterior population and the remaining rollout budget; use uniform only on empty/invalid support and record the fallback reason.

This integrated intervention combines the exact own-draw-conditioned rack target and posterior-invariant rejuvenation because they jointly specify a correct, diverse one-step rack posterior. Neither component is tuned separately on panel outcomes.

## Frozen courts

**Treatment:** Rust, NWL23, `macondo-simming`, depth 2, 6,000 ms/decision, 12 candidates, 64 trials, `equity_score_union`, uniform allocation, max-score reply, legacy rollout utility/transition, exact-endgame threshold 6, score-sacrifice guard on, and `--search-opponent-rack-model resample_move_observed_play`.

**Matched control:** identical court and total 6,000 ms/decision budget, with `--search-depth2-objective spread` and default uniform opponent racks. It has no inference sub-budget; actual total search compute must be reported for both arms so any saved/added compute is explicit.

**Guardrail:** treatment court vs `macondo-hasty-cgp`, diagnostic only.

## Correctness and fidelity gates

- Pre-change full pytest before implementation; focused posterior and native/Python parity tests; Rust release test suite; `maturin develop --release`; post-change full pytest before any strength panel. Preserve all project quality floors. No test and Macondo panel overlap.
- Tiny-bag exhaustive tests compare the accepted resample-move distribution against exact enumeration; verify the MH detailed-balance ratio, duplicates/blanks, legal observed-play support, known own draw, rack/bag accounting, and candidate tile conservation.
- Verify public-only information; hidden opponent rack state must not enter proposals or likelihoods.
- Add diagnostics for attempted/accepted proposals, unique rack count, ESS before/after resample-move, inference milliseconds, support failures, and deadline/uniform fallbacks.
- Treatment screen continues only if valid resample-move updates occur on at least 90% of eligible observed-play decisions, tile conservation is exact, and at least 80% of eligible updates complete their rejuvenation before the 4,000 ms inference deadline. Otherwise stop for fidelity failure with no strength conclusion.

## Seeds and panel continuation

Seeds were registered in `docs/plan/benchmark-seeds.md` before this preregistration and implementation:

- Treatment screen: `20265046`-`20265050` (5 games; 2h wall cap).
- Conditional matched-control screen: `20265051`-`20265055` (5 games; run only if treatment screen clears fidelity and is not clearly harmful; 2h wall cap).
- Conditional treatment exploration confirm: `20265056`-`20265075` (20 games).
- Conditional matched-control exploration confirm: `20265076`-`20265095` (20 games). Treatment/control confirms share a 4h wall cap.
- Treatment guardrail: `20265096`-`20265100` (5 games; diagnostic).

Stop the treatment screen after correctness failure or clearly harmful outcomes under the approved exploration policy. Continue to exploration confirms only if the treatment screen mean is above -40, score rate exceeds .15, and all fidelity gates pass. A confirm result is discovery evidence only. It cannot clear rung 13.

## Analysis and decision rules

For each completed arm report mean spread and 95% CI, score rate, wall time, mean Mitsake compute per decision, opponent compute/timeout, cap hits, inference time, updates, ESS, unique racks, accepted proposals, fallbacks, and treatment-minus-control difference with approximate Welch 95% CI. Include JSON, exact CLI, dirty/clean HEAD, same-seed timeline replay for each completed game, and 3-5 loss patterns. Replays remain diagnostic; live panel JSON is authoritative.

- Fidelity failure: stop; no strength conclusion.
- Early harmful stop or screen mean <= -40 / score rate <= .15: do not run confirms; label incomplete early stop or crushed only if the full 5-game rule is met.
- Otherwise, if fidelity passes, run both registered 20-game arms serially within the combined 4h cap and the 8h total effort limit.
- Exploration positive/ambiguous/loss outcomes do not promote. Any adoption must first be locked and tested on a new, preregistered EX-182 significant-win confirm: mean >= +8 and 95% CI lower > 0.

## Provenance

Mechanism sources: Richards & Amir, [*Opponent Modeling in Scrabble* (IJCAI 2007)](https://www.ijcai.org/Proceedings/07/Papers/239.pdf); Bard & Bowling, [*Particle Filtering for Dynamic Agent Modelling in Simplified Poker* (AAAI 2007)](https://poker.cs.ualberta.ca/publications/AAAI07-om.pdf); Gilks & Berzuini, [*Following a Moving Target—Monte Carlo Inference for Dynamic Bayesian Models* (JRSS-B 2001)](https://academic.oup.com/jrsssb/article/63/1/127/7083331). This implementation is original; no code or data tables are copied.
