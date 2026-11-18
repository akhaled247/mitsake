# Post-M717 three-family slate: route M718

**Date:** 2026-11-17. M717's Compute-allocation family ends inconclusive. B3's regret point estimate was 4.27 points/root worse than the equal-call heuristic-ranked control; its interval crossed zero. B3 sampled a mean of 20 unique actions and spent 12 of 32 calls on repeat pulls, while static equity-top-1 matched the local 64-action reference on 55% of roots. This is a diagnostic about one top-64 support and local depth-2 evaluator, not competitive strength. Do not tune B3 on these roots. Compute family streak=1.

## Independent investigations

### First-principles theorist

M717's best arm (static equity-top-1) had mean simple regret 1.88, versus 11.75 for a 32-call sample of the top 32 and 16.02 for B3. In this selected support, extra noisy root evaluations displaced a strong static prior. That does not identify the engine's actual weakness: all values were from the same fixed depth-2 evaluator, and no move could leave the top-64 support. To improve general play, the search needs either better continuation semantics or a better model of what hidden-information opponents can actually do. Increasing root simulations is not supported by M717.

### Adversarial critic

Search work M683 and M694 did not test their MCTS mechanisms: M683's low-bag public cohort was too rare, and M694's fixed RandomAgent fixture had no eligible root. M687 found that exact hidden-world search exceeded its per-root cap on three of ten development states. A new search hypothesis must not repeat low-bag fixture scarcity or depend on the infeasible exact oracle. It must specify which decisions are shared across indistinguishable hidden worlds and enforce bounded approximate work.

### Cross-domain researcher

Arjonilla, Saffidine & Cazenave's *Perfect Information Monte Carlo with Postponing Reasoning* (2024 preprint) provides a concrete transfer. EPIMC samples determinizations but delays the perfect-information leaf evaluator until depth d, accumulates the intervening public/information-state subgame, then solves that subgame with an imperfect-information method. Their Algorithm 2 samples one action per determinization/iteration to control branching. They report tests across five OpenSpiel games and argue postponement can reduce strategy fusion. Scrabble has publicly observable placements and hidden racks, so public histories can merge worlds; however, Scrabble has much larger branching and a long horizon. The source's finite-game argument does not make a practical Scrabble search feasible. Source: [arXiv paper and version](https://arxiv.org/abs/2408.02380), [full text](https://arxiv.org/html/2408.02380), version 1, 2024-08-05, CC BY-SA 4.0. No source code will be copied.

### Algorithm inventor

Candidate A: **bounded delayed-resolution subgame search**. For each hidden-rack determinization, traverse only a fixed number of sampled public moves before applying the frozen leaf evaluator. Merge identical public information states/action identities into one sampled subgame; solve that bounded subgame with a no-strategy-fusion root policy, initially exact on tiny fixtures and then regret-matched or public-state maximin on a small Scrabble abstraction. This differs from M683's public-key UCT statistics: the state object here is an explicit sampled subgame whose information-set policy is solved after collection, and leaf evaluation is postponed.

Candidate B: **action-likelihood rack belief with profile uncertainty**. Reuse only the design principle from M704's predictive signal; develop a compact per-profile policy likelihood and update rack particles without repeated full-support traversals. M705's phase heterogeneity and M697/M708 runtime failures make prediction calibration and latency the first gates.

Candidate C: **decision-focused pairwise value model**. Fit action-order comparisons or regret directly instead of predicting absolute depth-2 returns, then evaluate on fresh roots. M714/M716 both missed advancement and M716's contextual point estimate was favorable but uncertain; a new cohort and fixed training objective would be required, with no M716 heldout reuse.

### Experimental scientist

Candidate A's smallest discriminating test is an exact finite hidden-world fixture where perfect-information per-world continuation chooses incompatible actions at the same public information set. Verify that delayed subgame solving returns a legal shared policy and exactly matches an independent information-set minimax oracle. Then use a bounded seed-free Scrabble position to measure public-state node merging, runtime, and value parity on one-ply/tiny-bag continuations. No heldout strength comparison until the mechanism and budgets pass. This separates a strategy-fusion correction from rollout count or evaluator tuning.

### Performance engineer

Candidate A risks explosive subgame growth, so freeze depth, candidate support, sampled-action branching, transposition key, memory limit, and parent-enforced timeout before any cohort. Store public-observation keys incrementally; do not reconstruct full histories on every lookup. M683 demonstrated that public keys can omit hidden racks, but its implementation required identical support at merged states. EPIMC subgame edges must instead represent action identities and support availability across determinizations without falsely requiring every action to be legal in every world.

## Candidate slate

| Candidate | Primary family | Falsifiable mechanism | Evidence, information value, upside, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Bounded delayed-resolution subgame search** | Search structure and endgame solving | Delaying perfect-information leaf evaluation and solving the merged information-state subgame reduces strategy-fusion regret on exact tiny worlds, then remains feasible on fresh Scrabble roots. | Targets a fundamental hidden-information limitation; EPIMC provides a distinct algorithmic template. M683/M694 hypotheses remain untested due cohort infeasibility, and M687 exact search was too slow. Very high upside and uncertainty; stage-gated cost. |
| **B. Compact profile-conditioned rack belief** | Belief state, rack inference, and hidden-information modeling | Frozen action likelihoods improve heldout rack calibration while meeting update deadlines. | M704 predictive signal; M705 inconclusive with profile heterogeneity; M697/M708 high-bag cost. High potential, high runtime/distribution risk. |
| **C. Direct decision-loss action ranking** | Evaluation, utility, and learned value/policy models | Pairwise/ranking loss improves fresh-root simple regret over static equity and frozen additive value at matched references. | M716's contextual point estimates were favorable but uncertain, while M714/M716 both missed gates. Medium implementation cost; overfit and evaluator-target risk. |

## Selection

Select **Candidate A as M718**, primary family **Search structure and endgame solving** (streak 1). It has the highest potential impact because it changes how mitsake reasons across hidden racks rather than allocating more calls to the same shallow evaluator. Its test can first falsify the mechanism exactly on a tiny world before any game-position value or seed use, and the known cohort/oracle bottlenecks are explicit design constraints. Before implementation, preregister the tiny information-set counterexample, independent oracle, bounded Scrabble feasibility fixture, node/action identity semantics, compute/memory caps, and stop conditions. A Tier1 pass authorizes only the next frozen stage, not Macondo seeds or production integration. No M717 roots or values are reused.
