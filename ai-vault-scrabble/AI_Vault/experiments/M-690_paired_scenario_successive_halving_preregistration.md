# M690: paired-scenario best-arm identification for root move selection

**Date:** 2026-11-16  
**Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M689 action support).  
**Secondary family:** Root candidate generation/action support (fixed top-four support only).  
**Status:** Preregistered design; no M690 implementation or data run yet.

## Motivation and hypothesis

M689's support generator was legal and value-parity exact but did not produce the preregistered latency reduction. Its treatment completed a median 17 simulations versus 11.5 for control at nearly equal latency, while no decision quality was measured. M682's BAI allocator comparison was blocked before any allocator samples by exact-oracle timeouts. These outcomes motivate a distinct bounded test of sample allocation, without reusing either cohort.

**Hypothesis:** Under a fixed budget of 24 two-decision rollout evaluations for four fixed root actions, paired-scenario successive halving (PSSH) identifies the action with the highest expected rollout value more accurately than UCB1 allocation, measured as lower simple regret against an independent scenario reference, across held-out ordinary NWL23 public positions.

This is a rollout-model decision-efficiency hypothesis, not a claim that the rollout proxy is the true game value or improves playing strength. BAI-MCTS (Kaufmann & Koolen, NeurIPS 2017) motivates explicit root best-action identification over sequential stochastic payoffs; its bounds do not automatically transfer to this finite, paired, shallow Scrabble rollout.

## Frozen algorithms and outcome definition

- At each public position, use the native static-equity top four legal plays in its deterministic native order. The same support is used by both allocation methods. Pass is not added when legal plays exist; a no-play position is excluded before treatment and counted as a collection rejection.
- A scenario samples a physical opponent rack and refill sequence uniformly from the public unseen multiset using a frozen deterministic scenario seed. Apply one candidate root play, a fixed GreedyAgent opponent reply, then a fixed GreedyAgent root-player reply when legal. Reward is the repository's existing root-player spread utility minus initial spread. No policy adaptation occurs within this diagnostic.
- Each root action has 24 exploration-scenario outcomes, with scenario index matched across all four actions (common random numbers). PSSH spends two scenarios per action, retains the two actions with highest sample means (native-order tie break), then spends the remaining 16 evaluations equally across the survivors; recommend the survivor with highest mean over all its samples.
- UCB1 receives the identical 24 evaluations per position and the same four action/scenario outcome matrix, starts with one evaluation per action, chooses the highest `mean + sqrt(2*ln(t)/n)` arm (native-order ties), and recommends highest final sample mean. The sampler's deterministic treatment schedule is preregistered and tested before outcome generation.
- Independently generate 128 reference scenarios per action using a disjoint seed domain. The reference mean for each action is the average of its 128 rewards. For selector `a`, simple regret is `max_j(reference_mean_j) - reference_mean_a`.
- Primary outcome is paired held-out position mean of `UCB1 simple regret - PSSH simple regret` (positive favors PSSH), with a position-cluster bootstrap 95% interval. Secondary outcomes: selection disagreement, phase-stratified regret, scenarios/evaluations per move, and elapsed time. The reference is a finite Monte Carlo proxy, not exact minimax or competitive ground truth.

## Experimental sequence and gates

1. **Tier 1:** Implement pure allocation schedules and deterministic tests for exactly 24 calls, 2-per-arm initialization, 2-survivor elimination, native-order tie behavior, common scenario indexing, deterministic output, and no leakage of reference values to selectors. Test rollout legality, tile conservation, hidden-world seed determinism, and utility identity on tiny fixtures. A correctness failure stops the experiment before cohort reservation.
2. **Tier 2:** On fresh local pilot positions, verify the treatment receives only the 24 exploration outcomes, the reference uses disjoint scenario IDs, and the reference rankings stabilize under a second independently generated 128-scenario batch. Measure rollout cost and total runtime before opening held-out values. If the registered resource ceiling of 30 seconds/root or 20 minutes total cannot be met, stop and disposition as infeasible; do not reduce reference size or raise caps within M690.
3. **Tier 3:** After code, native binary, NWL23 lexicon, leave/evaluation dependencies, seed protocol, and command freeze, reserve local NWL23 RandomAgent source seeds 6900001-6900200 for 12 development roots and 6900201-6900400 for 12 held-out roots, each split sampled in ascending seed order up to its quota. One eligible root/game; retain the acting public rack and board, but no opponent rack or ordered bag. Collect development first; freeze both root cohorts and candidate supports before any rollout values. Evaluate development only first.
4. Open the held-out simple-regret outcomes only after development integrity passes, at least 10/12 development roots complete, and the preregistered reference-stability check passes. The held-out adoption diagnostic passes only if the paired mean regret reduction is positive and the 95% interval's lower endpoint is above zero; evidence against if its upper endpoint is below zero; otherwise inconclusive. Do not tune or repeat against held-out values.

One collection/evaluation attempt, no seed replacements, root substitutions, or reruns after outcomes. Retire all reserved local seed blocks after use, including unused IDs. No Macondo seeds are part of M690. No strength inference, defaults, champion, ladder, or EX-182 changes under any outcome.

## Falsification and limits

The mechanism hypothesis is falsified for this specified rollout setting if held-out regret reduction is zero/negative with the interval wholly at or below zero. An interval crossing zero is inconclusive, not confirmation. If the reference rankings fail the stability check, M690 cannot adjudicate allocation quality because the oracle proxy is too noisy. If runtime or the >=10/12 development completion gate fails, classify as infeasible before heldout. Results cannot show general competitive strength, external validity beyond the sampled NWL23 random-game states, or that the fixed Greedy rollout policy is strategically correct.

## External source and transfer record

- Kaufmann & Koolen, *Monte-Carlo Tree Search by Best Arm Identification*, NeurIPS 2017: https://proceedings.neurips.cc/paper/2017/hash/a6d259bfbfa2062843ef543e21d7ec8e-Abstract.html. Mechanism: summarize deeper-tree payoffs as confidence intervals at depth one, then use a best-arm identification procedure at the root. Original setting: sequential stochastic game-tree payoff sampling; the paper reports sample-complexity guarantees and experiments. Transfer: motivates allocating samples to identify the best Scrabble action rather than minimizing cumulative regret. Small experiment: compare a fixed-budget elimination allocator to UCB under equal rollout calls and independent reference scenarios. Risk: our samples are shallow, policy-dependent and may be paired; do not reuse the theorem as a guarantee.
- OpenSpiel MCTS implementation: https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/mcts.py. Reference mechanism: UCT/PUCT selection and root visit statistics; source documentation explicitly notes standard MCTS has no special imperfect-information handling. Transfer is limited to a baseline selector concept; no code copied.
- Macondo implementation overview: https://domino14.github.io/macondo/howitworks.html. It describes equity-ranked candidate plays, sampled opponent racks/replies, and its own two-ply simulations. Transfer: motivates a rollout proxy close to the local engine setting; source code is not copied.

## Artifact and promotion policy

The M689 runtime result remains qualified because its freeze omitted the loaded native extension; see `M-689_implementation_freeze_amendment01.md`. M690 must hash the actual loaded native binary and build provenance before any seed invocation. Follow the repository's existing experiment registry, freeze, seed ledger, disposition, and champion-promotion procedures. M690 is diagnostic only and cannot promote a candidate.
