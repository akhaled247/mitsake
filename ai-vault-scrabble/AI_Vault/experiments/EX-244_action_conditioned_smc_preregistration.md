# EX-244 preregistration: action-conditioned rack SMC

## Hypothesis and primary intervention

EX-243 failed to preserve its particle history because unconditional rack particles almost never contained the complete multiset of a newly observed opponent play. A persistent rack particle filter that proposes legal racks conditioned on the observed play and known tile draws, then applies exact target-to-proposal importance correction, will avoid this support collapse and produce a more informative opponent-rack distribution than a matched-budget EX-182 search.

The single primary intervention is the **guided action-conditioned SMC proposal with exact importance correction**. Do not change the opponent action likelihood or its EX-222 temperature 6, particle count (256), ESS resampling threshold (128), rollout evaluator, candidate set, trials, objective, score guard, or endgame threshold. EX-243's posterior is not reused as strength evidence.

## Frozen search package

- Rust engine, depth 2, `equity_score_union`, 12 candidates, 64 requested trials, legacy score utility and max-score reply, threshold 6, spread objective, score-sacrifice guard.
- Treatment rack model: persistent action-conditioned SMC. Uniform initialization; condition proposals on the known own draw and the observed opponent played multiset; preserve blank identities and exact tile counts; use an importance weight that accounts for each ancestor's proposal normalizer and target transition. Resample systematically below ESS 128. Keep a 256-particle population.
- Matched control: uniform opponent-rack model with the same depth, candidates, trials, evaluator, and 6,000 ms cap.
- Both arms use a **6,000 ms per-decision cap** for exploration. Promotion remains frozen to the official EX-182 1,200 ms court.

## Correctness gate before strength panels

1. Full pytest baseline and post-change run; preserve all existing quality floors.
2. Exact enumeration on small artificial tile bags must match the guided proposal's target posterior and normalized importance weights, including ancestor-specific proposal normalizers.
3. Verify duplicate tile counts, blank identity, known own draws, opponent plays/refills, exchanges, passes, low bag counts, and exhaustion.
4. Verify particles never use hidden opponent-rack information, history persists across updates, ESS/resampling statistics are correct, and a valid action-conditioned proposal does not fall back merely because unconditional prior support missed the played tiles.
5. Verify the Rust depth-2 consumer matches the weighted rack distribution supplied by Python; build the native extension in release mode.

No panel runs unless all correctness gates pass. A failed gate is an implementation failure, not a strength result.

## Amendment 1 — delayed action-conditioned refill proposal (before implementation)

The phrase “action-conditioned proposal” is implemented as a proposal over the opponent's *unobserved refill draw*, never as a direct mutation of an already sampled rack. Each particle therefore carries (a) the opponent rack remaining immediately after the most recently observed play, (b) the residual bag before that opponent's refill, and (c) the refill count. At the next observation, let `A` be the newly observed opponent play and `M` be the multiset in `A` not already in the carried rack. Propose the prior refill multiset from the residual bag conditional on containing `M`. Its exact proposal normalizer is the multivariate hypergeometric probability that a uniform refill of the registered size contains `M`; multiply the particle weight by this normalizer, then by the exact likelihood of the agent's known draw and the unchanged opponent-move likelihood. Remove `A` from the proposed rack, validate public unseen/bag/rack transitions, and carry the resulting post-play/pre-refill state forward. Sample an unconditional predictive refill from that state for the current search's rack distribution, while retaining the pre-refill state for the next observation-guided update.

For the first observed opponent play, sample the initial hidden rack uniformly from public unseen tiles conditioned on containing the played multiset; correct by the exact hypergeometric inclusion probability, then apply known-draw and move likelihoods. This initializes the same latent pre-refill state. The proposal changes only a physically random draw and uses an exact target/proposal ratio; it does not alter the rack in place. EX-244's single intervention remains persistent SMC with an action-conditioned proposal, now specified at the actual stochastic transition. Seeds and other gates are unchanged. This amendment is registered before implementation and before any EX-244 panel.

## Registered panels and time limits

Fresh EX-244 seeds were registered in `docs/plan/benchmark-seeds.md` before this preregistration:

- Treatment screen: `20264521`â€“`20264525`, 5 games.
- Matched-control screen: `20264526`â€“`20264530`, 5 games.
- Treatment exploration confirm: `20264531`â€“`20264540`, 10 games, only if eligible.
- Matched-control exploration confirm: `20264541`â€“`20264550`, 10 games, only with treatment confirm. The treatment and control confirms form a combined 20-game exploration confirm.
- Treatment hasty-cgp guardrail: `20264551`â€“`20264555`, 5 games, non-collapse diagnostic.

Cap each five-game screen at two hours and the combined 20-game confirm at four hours. A timeout consumes the block; partial panels do not support strength inference. Pair same-seed timelines with every completed panel game and mirror all treatment flags. Record actual search and Macondo time, cap hits, proposal ESS, fallback rate, replay divergence, and 3â€“5 loss patterns.

## Decision rules

- Stop before screens for any correctness failure or if the treatment cannot implement the preregistered target and proposal correction.
- A screen is discovery evidence only. Do not promote on its point estimate.
- Continue to the exploration confirm only when screen behavior and diagnostics support the registered mechanism, within the total time cap.
- Report treatment and control means with 95% CIs, and the treatment-minus-control difference with a 95% CI on confirm. Exploration success requires a difference of at least +8 and a CI lower bound above 0 to motivate a locked promotion candidate; it does not clear rung 13.
- Formal rung 13 still requires a separate fresh-seed confirm against `macondo-simming` on the frozen EX-182 official court: mean spread at least +8 and 95% CI lower bound above 0.

## Baseline, revision, and provenance

Pre-change full pytest after EX-243: 457 passed, 1 skipped. The working tree is dirty at HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; this hash does not contain the uncommitted EX-243 implementation or EX-244 changes. Sources and license notes are in [`M-258_action_conditioned_particle_survey.md`](M-258_action_conditioned_particle_survey.md). No Macondo or GPL implementation is copied.

## Amendment 2 — joint action and known-draw proposal (before v2 panels)

The first implementation followed Amendment 1 but guided only on tiles required by the opponent play, then multiplied by the known own-draw likelihood. Its treatment screen on `20264521` did not complete: one game line was emitted, then the treatment runner remained idle without a Macondo child and produced no JSON or timeline. Treat the entire `20264521`–`20264525` block as consumed/incomplete; the lone console spread is not panel evidence. The matched EX-182 control screen completed on `20264526`–`20264530`: mean spread −0.8 (95% CI −49.71 to +48.11), 2–0–3, at a 6,000 ms cap. This is compute and harness context only.

Before the amendment-2 screen, the proposal is strengthened to condition jointly on (a) the observed opponent play's required refill tiles and (b) the agent's known next draw from the residual pool. For each tile type with pool count `c`, proposed refill count `x`, required count `r`, and known own-draw count `d`, the dynamic-program coefficient is `C(c,x) * C(c-x,d)`, with the exact joint normalizer divided by `C(N,n) * C(N-n,m)`. This samples from the correct physical refill distribution conditional on both observations; the importance correction is that joint event probability. The move likelihood remains outside the proposal and is multiplied afterward. The first observed play uses the same joint sampler with the initial opponent rack in place of the refill. This avoids generating particles whose residual bag cannot supply the known draw and preserves the exact transition target.

The second implementation pass and all new strength panels use fresh blocks registered below in `docs/plan/benchmark-seeds.md`: treatment screen `20264556`–`20264560`; matched-control screen `20264561`–`20264565`; treatment/control 10-game confirms `20264566`–`20264575` and `20264576`–`20264585`; guardrail `20264586`–`20264590`. The original v1 control block remains a standalone diagnostic and will not be paired with the amended treatment for an inferential comparison. All correctness gates remain mandatory, and the 2-hour/4-hour exploration caps remain unchanged.

## Final disposition — implementation fidelity failure

The Amendment 1 treatment screen stalled after one console game and produced no JSON; the matched control screen completed at −0.8 (95% CI −49.71 to +48.11). The Amendment 2 proposal passed small-state and unit checks but a direct multi-turn diagnostic still showed `guided_refill_action_no_support` and particle-history resets. Per the preregistered gate, no Amendment 2 strength panels, confirm, or guardrail ran. There is no strength conclusion. Seeds `20264521`–`20264525` are consumed/incomplete, `20264526`–`20264530` consumed, and all reservations `20264531`–`20264590` remain unused and unavailable for recycling. See [`EX-244 results`](EX-244_action_conditioned_smc_results.md).

