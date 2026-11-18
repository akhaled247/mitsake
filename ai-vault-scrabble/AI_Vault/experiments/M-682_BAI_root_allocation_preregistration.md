# M682 preregistration: confidence-bound root-action allocation

**Date:** 2026-11-16  
**Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M681 Search)  
**Secondary families:** Search structure; hidden-information modeling  
**Class:** Fixed-budget decision-regret diagnostic; no strength or promotion claim  
**Status:** Preregistered before implementation freeze and before M682 seed use.

**Amendment 01 (2026-11-16; before implementation freeze, seeds, or policy values):** Clarify missing-root analysis and stage feasibility. Development must complete at least 10/12 roots with exact oracle values and all 20 repetitions per arm, with no oracle mismatch, before heldout allocator outcomes may open; otherwise stop as development-infeasible. If 10 or 11 of the 12 frozen heldout roots complete with exact oracle values and 20 repetitions per arm, the primary mean and root-cluster bootstrap use all completed roots with equal weight. The fixed positive-root gate remains at least 9 of the 12 selected roots; incomplete roots count as not positive. Fewer than 10 complete roots remains infeasible. This clarifies stage advancement and missing-root analysis without relaxing the heldout completion floor or advancement threshold. The heldout bootstrap seed is 6826001, with 20,000 resamples of complete root clusters.

**Amendment 02 (2026-11-16; before implementation freeze, seeds, scenario-audit execution, or allocator values):** Operationalize preregistered item 5's fixed-seed assignment and marginal-independence audit. On synthetic unseen multiset A×3/B×2/C×5, rack size 7, generate 5,000 scenarios from `scenario_seed("M682-scenario-audit", 1, i)` for i=0…4999. Require all 64-bit scenario seeds unique; repeat each assignment for eight arm identifiers and require identical opponent rack and ordered bag; require each scenario's assignment identical on repeat. Across the 5,000 rows, the opponent-rack A count mean must be within 5 standard errors of the exact hypergeometric mean (2.1; standard error 0.7/√5000), and each first-bag-token frequency must be within 5 binomial standard errors of its exact probability (A=.3, B=.2, C=.5). For each of the four binary indicators (rack contains A at least once; first bag token is A, B, or C), absolute lag-1 Pearson correlation must be at most 5/√4999. Each arm uses this same fixed scenario-index sequence, so these marginal tests are identical per arm; cross-arm dependence is deliberate and is not tested as independence. Failure blocks seed use as a scenario-generation implementation failure. The audit program and complete JSON output will be included in the pre-collection implementation freeze.

## Hypothesis

On fresh reachable NWL23 low-bag roots, a confidence-bound best-arm allocator will select a higher-value move from a fixed top-equity candidate set than equal per-action sampling at the same rollout budget. The exact reference value is the expected terminal spread after the selected root move and one frozen GreedyAgent opponent response, including exact hidden-rack/bag uncertainty, refill chance, and terminal adjustment.

This is a one-root-action decision diagnostic. It does not test a two-own-decision information-set policy, full-game strength, or candidate-set recall beyond the frozen top-eight static-equity actions.

## Algorithm and fixed-budget control

Each candidate root move is an arm. One arm evaluation samples one complete physical tile scenario from the public unseen multiset, applies that candidate move, refills without replacement, lets the opponent respond with the same deterministic GreedyAgent, refills the opponent if applicable, and returns terminal score spread minus the root's starting spread. For common random numbers, treatment and control share the same scenario seed indexed by (root, repetition, scenario_index) across arms. Each arm's marginal scenario sequence must remain IID; dependence between arms is permitted and is not used to assert independent paired-arm errors.

Freeze the top **8** legal plays by the current static-equity ordering (equity, score, tie_key). Require at least eight legal plays. Both allocators receive **256 arm-scenario evaluations** per repetition:

- **Control:** 32 independent scenarios for each of the eight arms; recommend the largest sample mean.
- **Treatment:** initialize each arm with two scenarios. Thereafter, choose the incumbent with the largest sample mean and the challenger with the largest upper confidence bound among the other arms. Evaluate each of those two arms once using the next shared scenario index. Continue until 256 total arm-scenario evaluations are spent; recommend the largest sample mean, with the frozen tie rule.

For arm i, derive a finite reward interval [L_i,U_i] from the known root move score, a board-specific upper bound on the opponent's next play score, and a maximum terminal adjustment of 140 points in either direction. The board-specific upper bound enumerates every possible horizontal and vertical main-word span: the interval endpoints must not extend through an occupied neighbor; every empty square inside the span is treated as a newly placed tile; at most seven new tiles are allowed; each new tile is assigned face value 10; unused premiums are applied exactly; existing tile values are retained; up to seven perpendicular cross-words are scored with the same overestimating assignment; and a 50-point bingo is added when seven tiles are placed. The maximum across these geometric possibilities is an upper bound because the enumeration ignores rack availability, lexicon validity, and connection constraints, all of which can only remove plays. Tier 1 must verify this bound against generated legal plays on reachable states and exhaustive tiny-board geometry fixtures before any cohort seed is used.

Let R_i = U_i - L_i, K=8, and global delta=0.05. After n samples of arm i, use the time-uniform Hoeffding radius:

    rad(i,n) = R_i * sqrt(log(2*K*n*(n+1)/delta) / (2*n)).

The interval is the sample mean plus/minus this radius, clipped to [L_i,U_i]. The union bound over all eight arms and all positive sample counts gives simultaneous coverage at least 95%, assuming the arm-wise scenario sequence is IID and the reward bound is valid. The bound does not require independence across arms. Do not substitute empirical ranges, tune confidence levels, or claim BAI-MCTS theorem guarantees.

## Exact oracle and correctness gates

The reference evaluator independently enumerates physical tile-index subsets for the opponent rack and physical bag permutations/refills, then explicitly applies Scrabble state transitions. It must not call the primary belief posterior or Monte Carlo rollout path. It computes exact expected terminal spread for all eight candidate moves using rational weights.

Before seed use, verify:

1. The board-specific reward bounds contain every legal one-ply response reward on deterministic fixtures and fresh legal-state fixtures.
2. Treatment intervals cover exact arm means under adaptive stopping in at least 95% of 5,000 preregistered synthetic bounded-tree repetitions, with no arm/repetition excluded.
3. Physical-index exact values match a separately written multiset-probability calculation on small fixtures.
4. Every candidate move is legal; all chance transitions conserve the 100-tile inventory and draw without replacement.
5. Common scenario seeds produce identical hidden physical tile assignment and bag order across candidate arms, while each arm's marginal sequence passes the fixed-seed independence audit.

Any reward-bound failure, oracle mismatch, invalid action, or interval-coverage failure blocks M682 cohort collection. It is an implementation/correctness failure, not evidence about allocator quality.

## Fresh cohort and split

- Generate one local NWL23 RandomAgent-vs-RandomAgent game per fresh seed **6820201-6820240**. Development seeds: 6820201-6820220. Heldout seeds: 6820221-6820240.
- Capture only the first eligible root/game with a seven-tile acting rack, bag size 1-3, both racks nonempty, and at least eight legal plays.
- Store public board/history/scores, acting rack, public unseen multiset, bag count, and source seed only. Never serialize the opponent rack or bag order.
- Retire every seed after its single collection attempt. Require at least 12 eligible roots in each split; otherwise classify cohort-infeasible without allocator-value evaluation.
- Select the first 12 eligible roots by ascending source seed per split. Freeze cohort membership, candidate actions, public input hashes, source/runtime hashes, and all repetition seeds before computing any exact values or rollout outcomes.

## Compute, repetitions, and heldout gates

For each selected root, run 20 paired algorithm repetitions with a preregistered deterministic scenario-seed derivation. The treatment and equal-allocation control use identical scenario indices and the same 256 arm-evaluation budget per repetition. The exact oracle is evaluated once per arm/root and is not charged to either allocator, but its runtime and expansions are reported separately. Cap each root's exact oracle at 250,000 physical branch expansions, 60 seconds, and 2 GiB. A root is complete only if all eight exact arm values, all 20 treatment repetitions, and all 20 control repetitions finish with integrity checks.

Run development first. Freeze exact values, all allocator outputs, interval coverage, root regrets, code, and development analysis before opening heldout allocator outcomes. Heldout outcomes are computed once. If fewer than 10/12 heldout roots complete, classify M682 infeasible; do not replace roots, relax caps, or inspect partial heldout arm values.

## Primary outcome and decision rule

For each allocator repetition, regret is the exact best value among the frozen eight candidates minus the exact value of the selected candidate. The per-root paired improvement is mean control regret minus mean treatment regret over 20 repetitions. The primary heldout statistic is the equal-weight mean of the 12 per-root paired improvements. Also report all root values, selected actions, exact candidate gaps, interval-coverage rate, action-selection frequencies, sampling allocations, scenario counts, runtimes, and exact-oracle expansions.

Advance the allocator as a decision-quality mechanism only if at least 10/12 heldout roots are complete and oracle-verified, mean paired regret improvement is at least **+1.0 spread point**, at least **9/12** roots have positive improvement, and a 95% root-cluster bootstrap interval has lower endpoint above zero. Otherwise report evidence against only if the mean is nonpositive and at least 9/12 roots are nonpositive with integrity and completion passing; all other outcomes are inconclusive. No multiple testing or threshold changes after outcomes. These criteria do not establish full-engine strength.

## Falsification, resource, and promotion boundaries

The registered useful-effect hypothesis is not supported if the exact heldout regret gate fails under complete oracle parity. If the board-specific reward bound or confidence coverage fails, the experiment is invalid and must be repaired in a new prospective implementation freeze before any fresh data. If exact arm values exceed the fixed cap, classify feasibility failure; do not substitute sampled values as ground truth.

M682 is compute-allocation research, not a Macondo strength panel. No production default, champion, ladder, or EX-182 change follows. Any strength claim requires a later fresh compute-matched competitive panel and the repository's official promotion gate. M674 tested a distinct uncertainty-directed racing proxy; do not reuse its code, thresholds, outcomes, or seeds. Do not use M681, M675, M680, M629, M626, or M630/631 heldout values or cohorts.

## Source transfer and provenance

- Kaufmann & Koolen, *Monte-Carlo Tree Search by Best Arm Identification*, NeurIPS 2017, https://proceedings.neurips.cc/paper/2017/hash/a6d259bfbfa2062843ef543e21d7ec8e-Abstract.html. Transfer: root best-arm identification with deeper stochastic outcomes summarized as confidence intervals. Original setting is stochastic game-tree search; its guarantees are not imported without verifying assumptions here.
- Silver & Veness, *Monte-Carlo Planning in Large POMDPs*, NeurIPS 2010, https://proceedings.neurips.cc/paper/2010/hash/edfbe1afcf9246bb0d40eb4d8027d90f-Abstract.html. Transfer: sample hidden states and plan online through a simulator. This motivates physical scenario sampling but does not specify the M682 allocator.
- Macondo implementation notes, https://domino14.github.io/macondo/howitworks.html. Transfer: practical Scrabble engines rank root moves with equity and use stochastic truncated lookahead. This supports the frozen candidate-set context only.

No external implementation code is copied. License and attribution constraints therefore do not require code reuse.

## Reproduction status

No M682 implementation, source/native freeze, or seeds are available yet. The next step is to implement the registered bound, adaptive allocator, and disjoint physical-index oracle; pass all Tier 1 checks; then create the implementation freeze and reserve/consume the fresh local cohort once.
