# M740 preregistration: heldout quality-diversity discovery of champion regret

**Date:** 2026-11-19. **Primary family:** Root candidate generation/action support. **Secondary:** Search structure, adversarial position discovery. **Class:** diagnostic algorithm-discovery experiment; no playing-strength or promotion claim. Selected in `M-739_post_disposition_three-family_slate.md`.

## Research question and mechanism

Does MAP-Elites preserve public low-bag Scrabble roots across behavioral descriptor cells where the frozen champion's selected action has high exact two-decision regret, and does this heldout elite regret exceed a uniformly selected root from the same cell?

The mechanism is per-cell selection pressure: global ranking can discard useful counterexamples from less frequent regimes, while a quality-diversity archive retains strong candidates across distinct state behaviors. M738 preregistered the archive but did not evaluate it; its source collector failed before cohort persistence or pilot/exact scoring. M740 is a new experiment with a fresh seed frame and materially changed data design: development roots alone select elites, independent heldout roots alone provide matched controls, and a hard per-stratum cap prevents quota overrun. Do not use M738 event traces, roots, pilots, values, or seeds. Do not use M739 labels.

## Source generation and leakage barrier

Generate fresh NWL23 `RandomAgent(mode="plays")` vs `RandomAgent(mode="plays")` games, at most one eligible root/game. Alternate target bag counts 1 and 2 by seed offset. Root eligibility is fixed: both rack sizes 7; target exact bag count; 12-120 legal plays; 2-32 distinct hidden-world hypotheses. Persist the actor's rack, public board, public history/scores, unseen tile multiplicities, legal count, frozen champion action identity, descriptor and seed provenance. Never persist the opponent rack or ordered bag.

**Quota invariant (hard):** maintain exact eligible-root counts `{bag_1: <=40, bag_2: <=40}`. Capture a root only if its assigned stratum count is below 40. Within each bag stratum, the first 20 captured eligible roots are development and the next 20 are heldout. As soon as both counts equal 40, stop the source loop immediately; do not invoke another game. Count assertions run before every capture, after every game, and at termination. If a stratum cannot fill by the end of the frozen source frame, retire the entire frame and do not widen quotas, eligibility, or frame size. A unit test must offer at least 100 eligible captures to each stratum and prove no count exceeds 40, with immediate termination after 40/40.

Use fresh local frame **7400201-7401400** (1,200 games maximum; no Macondo seeds). No replacement. Source event journal stores only seed, assigned bag count, eligible boolean, terminal status and elapsed time. Public roots are persisted once the exact balanced 40/40 cohort is complete. Any interruption or collector error retires the full frame; no resume or partial-root scoring.

## Frozen descriptors, QD selection, and heldout controls

Descriptor has 24 fixed cells: exact bag count `{1,2}`; hidden-world count `{1-8,9-32}`; legal-play count `{12-32,33-64,65-120}`; board occupancy `{<=35,>35}`. No post-data bin changes.

For each of the 40 development roots, compute a fixed 8-world pilot on the `equity_score_union` support of the first 12 actions plus the frozen champion action if absent. All actions share the exact same hidden-rack/draw worlds and evaluator seeds. Pilot regret is `max_action_mean - champion_action_mean`. MAP-Elites retains the highest pilot-regret development root per cell; ties use ascending `(seed, game_index, turn_index)`. Pilot values are not used to select heldout controls.

For every descriptor cell represented in both splits, choose one development elite and one heldout root uniformly using fixed PRNG seed 7401901, without replacement within heldout. Require at least 16 and at most 24 paired cells; sort pairs by descriptor key and write the complete pair identity/hash artifact before any exact values are opened. Controls are selected using descriptor and seed identity only, never heldout pilot/exact regret. Require at least 16 descriptor cells with development and heldout coverage; otherwise source feasibility fails and the frame retires.

## Exact oracle and compute limits

For each frozen pair, compute exact observation-consistent two-root-decision terminal spread over every physical hidden-rack/bag split, with one root action per identical public information set, without-replacement draws, and frozen GreedyAgent opponent. Compute the unrestricted root value and a separate value with the actual frozen champion action constrained only at the first root decision. Regret is unrestricted minus fixed-champion value; it must be nonnegative except exact ties. Verify each result against the independent physical-index enumerator on every selected pair before analysis.

Hard cap per exact root: **120 seconds, 250,000 expansions, 2 GiB RSS**. Aggregate pilot plus exact evaluation cap: **14,400 seconds**. Any selected-root timeout, cap breach, physical-index mismatch, incomplete pair, or integrity failure invalidates the full source frame; do not analyze partial values. Before Tier2, include a deterministic low-bag state where the independent physical-index oracle and exact solver match for both unrestricted and fixed-first-action values. Tier2 retains no regret values and has a 900-second aggregate cap.

## Outcomes, statistics, and falsifiers

Primary metric is heldout exact regret difference per paired cell: development-elite regret minus heldout-random-control regret, equally weighted by descriptor cell. Bootstrap occupied cells 20,000 times with PCG64 seed `7401902`; use percentile 2.5%/97.5% endpoints. Advancement requires at least 16 valid pairs, mean difference >= +0.50 spread points, and 95% lower endpoint >0. Evidence against requires 95% upper endpoint <=0. Other valid results are inconclusive. Integrity, quota, runtime, or oracle failures are infrastructure/feasibility outcomes and do not falsify QD.

Report source coverage by split/cell, quota stop events, elite/control IDs, paired values, oracle expansions/time/RSS, full hashes, and global-top pilot elite as descriptive only. Do not tune descriptors, quotas, pilot worlds, exact horizon, GreedyAgent, statistic, or thresholds after data. The development/heldout root split protects selection against direct pilot overfit; it does not remove source-game distribution bias or finite-horizon limitations.

A positive result shows only that the frozen QD process discovers more high-regret champion decisions than descriptor-matched random roots under this diagnostic. It does not show that those positions occur often in competitive play or that an intervention improves matches. Any policy change requires a new preregistered intervention and compute-matched multi-opponent confirmation; champion/default and official promotion gates remain unchanged.

## Tier gates and reproduction

Tier 1: archive replacement/tie determinism; descriptor boundary/property tests; exact 40-per-stratum cap and immediate stop; public-state/rack secrecy; legal action identity; hidden-world mass conservation; fixed-first-action <= unrestricted; exact/physical-index parity; deterministic heldout control selection; complete-game split disjointness; and bounded worker cleanup.

Tier 2: deterministic constructed low-bag legal state, exact two-decision feasibility and independent physical-index parity; no regret values retained. Source code/runtime/champion/NWL23 hashes and fresh-frame collision audit must pass before reservation. No external Macondo target seeds are involved.

External method: Mouret & Clune, [Illuminating Search Spaces by Mapping Elites](https://arxiv.org/abs/1504.04909), 2015. Transfer the per-descriptor elite archive only; published tasks do not validate Scrabble descriptors or regret fitness. No external code/data copied. All exact reproduction commands and final hashes must be recorded in the freeze and result artifacts.
