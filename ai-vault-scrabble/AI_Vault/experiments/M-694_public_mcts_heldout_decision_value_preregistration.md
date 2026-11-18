# M694 preregistration: public-information MCTS decision value on fresh quota roots

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (streak 1 after M693 Belief-state streak 2).  
**Secondary families:** Hidden-world sampling; compute allocation.  
**Status:** Preregistered before M694 implementation, fixture use, freeze, or seed reservation.  
**Claim class:** Local finite-horizon decision-value comparison only; no general strength or promotion claim.

## Question and hypothesis

M683 implemented public-observation MCTS that shares continuation statistics across hidden worlds with the same public observation, against a per-determinization control that keeps distinct continuation statistics. M683's algorithm-value hypothesis was not tested: its fixed 40-game cohort yielded one eligible root per split, below the ten-root floor. M686 later demonstrated that an outcome-blind first-ten quota sampler using the frozen M684 state-directed legal policy can obtain ten roots in each split within a fixed 250-game frame. M687 established that exact two-decision oracle evaluation is still infeasible on some roots (7/10 development completed); M694 therefore does not use an exact oracle.

**Hypothesis:** With identical top-four root supports, common physical tile worlds, and exactly 5 x 512 complete training simulations per arm, public-observation MCTS selects first actions with higher independent heldout two-root-decision utility than per-determinization search on fresh local NWL23 low-bag roots.

The mechanism under test is sharing second-decision action statistics across hidden worlds that yield the same public observation. Treatment and control use the same frozen M683 `PublicInformationMCTS`, rollout, and root support implementation. The experiment changes the evaluation design: a quota-collected fresh cohort and independent heldout physical worlds score the selected first actions, avoiding the M683 exact oracle that M687 found infeasible on 3/10 roots. This is a new heldout decision-value measurement, not a retune or reuse of M683/M686/M687 data.

## Fixed source and fixture frames

- Tier-1 fixture game: seed **6940001**, RandomAgent RNG seeds **6940021-6940022**. Fixture results are correctness/runtime only, excluded from all cohort metrics. One run; no replacement fixture.
- Fresh development source frame: local NWL23 RandomAgent-vs-RandomAgent games **6940201-6940450**, ascending; stop after ten eligible roots or all 250 seeds.
- Fresh heldout source frame: **6941001-6941250**, ascending; start only after ten development roots are collected and frozen; stop after ten eligible roots or all 250 seeds.
- Collect one first eligible public root per game. An eligible root has a seven-tile acting rack, bag size 1-3, nonempty opponent rack, and 4-40 legal plays. Use the M686/M684 state-directed legal source policy unchanged. The quota stop depends only on public eligibility before actions, simulations, or utility are computed.
- Require ten roots in each split. If either quota fails, stop and retire the full reserved blocks; no replacement seeds, pooling, eligibility changes, or algorithm-value evaluation.
- Persist public roots only: board, acting rack, public unseen multiset, scores, turn, bag/rack sizes, public history, and identity. Never serialize opponent rack or ordered bag. Verify tile conservation and root replay before freezing cohort membership.

## Algorithms and training budget

On each frozen root, rank legal plays by current static equity, then score, then `tie_key`; freeze the top four. Both arms use these same four first-action candidates, all legal plays plus pass at the second root-player decision, one frozen GreedyAgent opponent response, and exact physical without-replacement tile draws.

- **Treatment:** public-observation MCTS; continuation statistics are keyed only by the public observation representation in M683.
- **Control:** per-determinization continuation search; continuation statistics include opponent rack and ordered bag in the key. Root recommendations aggregate returns across the same sampled worlds.
- Each arm gets five independent repetitions of exactly **512 complete two-root-decision simulations per root**. The five repetitions start with empty trees. For every root/repetition/simulation index, both arms receive the same deterministically generated physical hidden rack and ordered bag. Training seeds use a new M694 domain tag and are frozen before evaluation.
- Recommend the first root action with the largest pooled root action mean in each repetition; exact ties go to the lowest frozen action index. Persist selected index, visits, root rewards, elapsed wall/CPU time, node count, and completion status. The simulation runner must verify 512 completed calls and matching paired scenario IDs per arm/repetition.
- Budget is equal in complete simulations and physical worlds, not assumed equal in CPU. Measure per-arm CPU and wall time. Report any cost difference; do not call the result compute-matched if median CPU per simulation differs by more than 10%.

## Independent heldout decision-value measurement

Run and freeze development public roots first, then collect/freeze heldout public roots. Complete and hash all five treatment/control training choices for all development roots. If the development completion gate passes, train heldout roots and freeze all five treatment/control choices across both splits. Do not compute or inspect any development/heldout utility values until all choices are frozen. Then evaluate each repetition's selected first action on **256 fresh physical worlds** per root, disjoint from every training world and shared between treatment and control. The development utility is descriptive only and cannot tune the heldout protocol; heldout utility is evaluated once under the frozen analysis.

For each heldout world and selected first action: instantiate the same legal root with that world assignment; apply the selected action; if not terminal, apply one deterministic GreedyAgent opponent response; if not terminal and the root player acts again, apply that player's highest static-equity legal play (pass only when no play exists). All policies receive only their `PublicView`; the sampled hidden world controls tile draws and the opponent's private rack but is not passed as a policy feature. Score is the root player's spread after this fixed two-root-decision path, minus the starting spread. This evaluator is common to both arms, independent of their training samples, and avoids the infeasible exact reference. It is a narrow short-horizon proxy, not game outcome or exact optimal regret.

For each heldout root, average treatment-minus-control utility over the five independent training repetitions and 256 paired worlds. The root is the bootstrap cluster. Primary statistic is the equal-root mean over complete heldout roots. Use a paired 20,000-resample root-cluster percentile bootstrap with fixed seed **6946001**.

## Gates and failure conditions

1. **Tier 1:** targeted tests must verify public-key equality across hidden worlds, control-key separation, identical physical scenario IDs, legal application, tile conservation, exact per-arm simulation counts, heldout/training seed disjointness, and parent timeout/process cleanup. Failure blocks all source seeds.
2. **Fixture feasibility:** on seed 6940001, complete all five 512-simulation repetitions per arm plus the independent evaluator smoke. A single root-arm stage has a 180s parent wall cap and 2 GiB memory cap. The fixture stores no comparison values in the experiment metric. Any timeout or integrity failure blocks source reservation.
3. **Freeze:** hash preregistration, amendments, collector, public-state serializer/rebuilder, MCTS/rollout/evaluator code, tests, validators/analyzer, loaded native extension, NWL23 lexicon, and leave-value table before reserving source seeds.
4. **Development:** run ten roots once. A root is complete only if both arms complete all five repetitions, all paired seeds match, both workers exit cleanly, and all 256-world evaluation calls are complete. Continue to heldout only with at least **8/10** complete roots and zero integrity failures. Otherwise stop and do not inspect heldout values.
5. **Heldout:** require at least **8/10** complete roots. Mechanism advancement requires mean treatment-minus-control utility >= **+1.0 spread point**, at least **7/10** positive root clusters, and the 95% bootstrap lower endpoint >0. Evidence against requires mean <=0 and at least 7/10 nonpositive roots with integrity/completion passing. Other outcomes are inconclusive. Incomplete roots do not count positive. No threshold or split changes after values are seen.

A local decision-value pass supports only this MCTS mechanism under the frozen RandomAgent-generated low-bag distribution and fixed Greedy/static-equity continuation. A fresh compute-matched Macondo panel is required before any general strength claim or integration/default/champion change. No Macondo seeds are reserved by M694.

## Falsification and interpretation

- If public-observation keys vary with hidden opponent rack/bag order, or control keys fail to distinguish those worlds, implementation is invalid.
- If common scenario IDs, physical tile conservation, legal transitions, simulation budgets, seed separation, or process cleanup fail, invalidate the affected stage and stop; do not repair against observed outcomes.
- If heldout improvement is nonpositive on at least seven roots and mean <=0, the registered useful-effect hypothesis is unsupported for this finite-horizon local setting.
- If the treatment appears better only because it consumes >10% more CPU per simulation, classify the utility comparison as resource-confounded; report the result descriptively without advancement.
- A positive heldout proxy with no later competitive-strength gain is a local decision-quality finding only. Do not tune on heldout outcomes.

## Prior work and external transfer

- M683 MCTS mechanism/code: `M-683_public_observation_mcts_preregistration.md`, `mitsake/scrabble_engine/m683_information_mcts.py`, `mitsake/scrabble_engine/m683_rollout.py`; M683 cohort infeasibility left action values unopened.
- M686 quota cohort construction: `M-686_quota_sampled_cohort_preregistration.md` and `mitsake/scripts/m686_quota_sample.py`; its ten roots per split established quota feasibility only. M694 uses its fixed source-generation policy with fresh seeds, not its roots, seeds, or outcomes.
- M687 exact-reference feasibility: `M-687_disposition.md`; exact values remain unpersisted and M686-heldout roots are prohibited from M694.
- Cowling, Powley & Whitehouse, *Information Set Monte Carlo Tree Search* (2012), https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf. Mechanism: share statistics at information sets to address determinization's strategy-fusion weakness. Assumption/transfer: a Scrabble player's decision may depend on public observation, not hidden rack/bag; M694 tests this keying on tile-conserving worlds and a fixed opponent policy. No general guarantee is assumed.
- OpenSpiel algorithm documentation and implementation index: https://github.com/google-deepmind/open_spiel/blob/master/docs/algorithms.md. It provides a reference taxonomy/source pointer for IS-MCTS, not Scrabble evidence. No source code is copied; licensing does not apply to the independently implemented Mitsake code.

## Seed and artifact policy

No M694 source or fixture seed has been reserved or used at preregistration. The existing global champion remains guarded legacy Rust depth-1 6x4. No production defaults, EX-182, ladder rung, benchmark threshold, or Macondo seed ledger policy changes.
