# M683 preregistration: public-observation Monte Carlo search

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (streak 1 after M682 Compute allocation)  
**Secondary families:** Belief-state sampling; compute allocation  
**Class:** Two-root-decision local decision-regret and feasibility experiment; no competitive-strength or promotion claim.  
**Status:** Preregistered before M683 implementation and seed reservation.

**Amendment 01 (2026-11-16; before M683 algorithm-value evaluation or cohort reservation):** Record isolated game seed `6830001` and RandomAgent RNG seeds `6830021-6830022` as Tier 1 feasibility work only. The local RandomAgent-vs-RandomAgent game reached a legal bag-1 state after 31 plies. This fixture is not part of seeds 6830201-6830240, has no hidden racks/bag order serialized, and will not be included in algorithm-value analysis. This transparent post-fixture note changes no hypothesis, eligibility, or threshold.

**Amendment 02 (2026-11-16; before source freeze, cohort reservation, and any algorithm-value analysis):** Align the search horizon and exact oracle with the independently established M675 two-root-decision diagnostic: play the first root action, apply one frozen GreedyAgent response with exact chance, make the root player's second decision, and then score the resulting spread. Do not apply a second GreedyAgent response after the second root action. The exact oracle chooses from **all legal plays plus pass** at the second root decision; treatment and control use that same full legal support. The first root support remains the frozen top four. A short Tier 1 simulator smoke had been run on fixture seed 6830001 before this clarification; it recorded only simulation counts/node counts and no value comparison or regret. The amendment aligns the evaluator to the exact M675 horizon without using M675 data, and changes no primary hypothesis or advancement threshold.

**Amendment 03 (2026-11-16; before source freeze, cohort reservation, and algorithm-value analysis):** The first Tier 1 validation wrapper expected pytest's textual `"N passed"` summary, but the repository's double-quiet configuration emitted only ten progress dots; it wrote a log and stopped before the exact fixture result. A separate focused rerun exited 0. Preserve the first output as `M-683_tier1_pytest.log`; the corrected wrapper uses the repository's `--override-ini addopts=` convention and a distinct v2 log. This is a reporting-only repair; tests, mechanisms, data, and advancement criteria are unchanged.

**Amendment 04 (2026-11-16; before source freeze, cohort reservation, or algorithm-value analysis):** Add a timing-only feasibility preflight using the already isolated fixture seed `6830001`: run one 512-simulation repetition of each arm with common scenarios, and persist only completed simulation counts, elapsed time, and parent timeout/cleanup status. Do not persist or inspect rewards, selected actions, or regret. The fixture has 227 root legal plays and is outside cohort eligibility; this is a deliberately conservative runtime probe, not evaluation data. Kill the worker after 180 seconds. A timeout is a feasibility result and must be reported before any cohort seed use; it does not authorize reducing the registered cohort budget or relaxing any gate.

## Motivation and hypothesis

M675 found a positive clairvoyance gap in four of five heldout low-bag roots when root decisions were constrained to public information. M681's exact public-root policy search was computationally infeasible, and M682's one-response exact oracle hit its wall cap on three of five attempted roots before its allocation treatment ran. The new hypothesis changes the search representation: sample hidden physical tile worlds, but share root action statistics across worlds that have the same public observation. A root policy must not condition on the hidden opponent rack or bag order.

**Hypothesis:** At equal scenario-evaluation budget, public-observation MCTS will have lower true two-decision root-action regret than per-determinization search, which may select a different second root action in hidden worlds that the player cannot distinguish.

The exact reference optimizes the second root decision within each public observation group, against the same frozen deterministic GreedyAgent opponent policy, over exact tile-without-replacement chance. Regret is measured only within the frozen top-four static-equity root-action support. This does not test full legal-action recall, deeper-game strength, or transfer to Macondo opponents.

## Algorithms

Freeze the top **4** root plays by current static equity (then score and `tie_key`) on each eligible state. At the second root-player decision, use all legal plays plus pass, with deterministic generator order. The exact reference and both algorithms use this same full support. Require 4-40 legal root plays.

- **Treatment: public-observation MCTS.** Each simulation samples a physical opponent-rack and ordered-bag assignment from the public unseen multiset. The root tree stores action counts and returns under a canonical public observation key consisting of board, score vector, player to move, root player's visible rack, bag count, consecutive-zero count, public history, and terminal state. Hidden opponent rack and bag order are excluded. At each root-player node, select an unvisited action first (lowest support index); afterward use `sample_mean + sqrt(2*ln(total_node_visits)/action_visits)`. Nodes merge across hidden worlds exactly when their public observation keys match. Opponent turns use the frozen GreedyAgent; tile transitions draw without replacement. Recommend the root action with the highest pooled sample mean.
- **Control: per-determinization search.** Use the same frozen action supports, sampled hidden worlds, scenario seeds, opponent policy, UCB1 formula, and total simulation count. At the root player's second decision, key action statistics by the full hidden determinization (opponent rack and ordered bag included), allowing world-specific continuation actions. Aggregate root-action returns over the same scenarios and recommend the highest mean. This is a diagnostic control for strategy fusion, not a recommended policy.
- Both arms receive exactly **512 complete two-decision simulations per repetition**, for **10 paired repetitions per root**. Common scenario seeds are indexed by (root, repetition, simulation index). The two arms use the identical scenario at each simulation index; adaptive arm/world dependence is allowed. The chosen action tie-break is lowest frozen action index.

## Exact reference and correctness gates

The exact oracle enumerates physical hidden rack subsets and bag orders, applies the candidate root action, uses exact without-replacement draws, applies one frozen GreedyAgent response, groups states by the registered public observation key, and exhaustively chooses the best legal second root action within each observation group. It stops after that second root action and reports rational score spread for each of the four frozen root actions. It must be independently cross-checked on tiny fixtures by a second multiset-probability implementation.

Per-root exact-oracle caps: 250,000 branch expansions, **60 seconds enforced by a parent process**, and 2 GiB RSS. A worker timeout must be killable, leave no child process, and persist a terminal status before the next root starts. Do not rely on cooperative branch polling as the sole wall-clock enforcement.

Before any M683 seed use:

1. Verify public-key equality across states that differ only in hidden opponent rack or bag order, and inequality after a visible board/score/root-rack/history change.
2. Verify tile conservation, exact legality, draw-without-replacement, and identical physical scenario assignments for both arms.
3. Verify that shared MCTS nodes merge two hidden worlds with the same observation and keep distinct observations separate; verify the control separates hidden worlds.
4. Verify MCTS and control each spend exactly 512 simulations and select only legal frozen root actions.
5. Match exact information-set values against the independent multiset oracle on small fixtures; verify public-observation exact values do not exceed the clairvoyant-world upper bound.
6. Run a synthetic non-yielding worker test to verify the parent deadline, process-tree cleanup, and durable timeout record.

Any key leakage, illegal move, transition mismatch, oracle disagreement, incomplete worker cleanup, or budget mismatch blocks seed use and is an implementation failure, not evidence about MCTS quality.

## Cohort and split

- Fresh local NWL23 RandomAgent-vs-RandomAgent games on seeds **6830201-6830240**; these are reserved only after implementation freeze. Development 6830201-6830220; heldout 6830221-6830240.
- Capture only the first eligible public root/game with a seven-tile acting rack, bag size 1-3, nonempty opponent rack, and 4-40 legal root plays. Persist no hidden opponent rack or bag order.
- Select the first 10 eligible roots by ascending seed in each split; require at least 10 in each. Freeze root membership, top-four actions, public inputs, scenario seeds, runtime/source hashes before exact values or MCTS outputs.
- Each root is executed once. Stop at a stage feasibility gate; no replacement roots or seeds and no widening eligibility after inspecting values.

## Staged evaluation and gates

Run development first. A development root is complete only if its exact values, all 10 repetitions of both algorithms, all 512 simulations per repetition, and integrity checks pass. Continue to heldout only if at least **8/10** development roots complete with no oracle mismatch and no worker-cleanup failure. Otherwise dispose as feasibility-infeasible; do not inspect heldout values.

For heldout, require at least **8/10** complete roots. Per root, paired improvement is mean control regret minus mean treatment regret over 10 repetitions. Primary statistic is the equal-root mean over complete heldout roots. Advance the decision-quality mechanism only if mean improvement is at least **+1 spread point**, at least **7/10** selected roots are positive (incomplete roots are not positive), and a 95% root-cluster bootstrap interval has lower endpoint above zero. Report all roots, action selection counts, regret, simulation counts, worker timeouts, runtime, oracle expansions, and cost. Evidence against requires a nonpositive mean and at least 7/10 nonpositive roots with integrity/completion passing; otherwise classify as inconclusive. Bootstrap seed 6836001, 20,000 resamples.

Do not tune on heldout values, change the support, simulation budget, eligibility, confidence interval, completion floor, or decision threshold after outcomes. No production/default/champion/EX-182 change follows, even if the local decision-regret gate passes. A later fresh compute-matched competitive panel is required to make a strength claim.

## Falsification and failure classification

- If shared-node statistics do not merge information-equivalent hidden worlds, the implementation is invalid.
- If the exact hidden-world oracle disagrees with the independent multiset oracle, the experiment is invalid.
- If public-observation MCTS has nonpositive heldout regret improvement with at least 7/10 roots nonpositive, the registered useful-effect hypothesis is unsupported in this finite horizon.
- If exact oracle completion or simulation throughput misses the stage floor, classify feasibility failure; do not substitute rollout values for exact truth or raise caps.
- If local regret improves but fresh competitive strength does not, retain the mechanism only as a diagnostic stepping stone.

## Sources and transfer

- Silver and Veness, *Monte-Carlo Planning in Large POMDPs*, NeurIPS 2010, https://proceedings.neurips.cc/paper_files/paper/2010/hash/edfbe1afcf9246bb0d40eb4d8027d90f-Abstract.html. Mechanism: belief-state Monte Carlo update plus MCTS using a black-box simulator. Transfer: sample Scrabble hidden tile worlds and update action nodes by public observations. Assumption: correct transition/observation semantics; Scrabble tile conservation makes that testable. No original guarantees are assumed for this finite-horizon opponent-policy model.
- Cowling et al., *Monte-Carlo Tree Search by Best Arm Identification*, NeurIPS 2017, https://papers.neurips.cc/paper/7075-monte-carlo-tree-search-by-best-arm-identification.pdf. Mechanism: root best-arm identification with confidence-guided deeper representative-leaf sampling. Transfer: informs future adaptive simulation allocation within the shared information tree, but M683 first tests node semantics and rollout value. No theorem transfer is claimed.
- OpenSpiel algorithm reference, https://openspiel.readthedocs.io/en/latest/algorithms.html. Its IS-MCTS entry is marked implemented but lightly tested. Transfer: treat information-set key and strategy-fusion behavior as explicit correctness gates.
- Macondo implementation notes, https://domino14.github.io/macondo/howitworks.html. Mechanism notes cover GADDAG generation, shallow endgame search, greedy completion, and cancellation via Go contexts. Transfer: use Mitsake's native move generation where legal and require parent-enforced worker cancellation. No Macondo implementation code is copied.
