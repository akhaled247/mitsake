# M682 post-disposition three-family research slate

**Date:** 2026-11-16. M682 Compute-allocation family streak: 1. No candidate may reuse M682 seeds, roots, sampled outcomes, or heldout values.

## Independent investigations

### A. First-principles theorist

Scrabble is a partially observable sequential decision problem. A rollout that samples a hidden rack independently for every action estimates separate determinized values; a policy that can condition future decisions on a hidden rack can accidentally choose different actions in worlds the player cannot distinguish. M675 measured a positive clairvoyance gap in four of five small heldout roots. The potentially important representation is therefore the *public information state*: share action statistics across hidden worlds at the same observation, and branch only when the player receives a real observation (board, score, own rack, bag count, public history).

### B. Adversarial critic

The M675 signal is narrow: GreedyAgent reply, very small bag, two root decisions, and only five heldout roots. M681 exact public-root search was computationally infeasible at its registered cap. M682 found exact one-response values feasible on two of five attempted development roots; three hit the cap before allocator sampling. A public-state tree may still inherit opponent-policy error, legal-move branching, and hidden-draw variance. A favorable local regret result must not be called general strength. Require a separate exact small-state oracle, cost-matched controls, and ordinary game play confirmation before any strength claim.

### C. Cross-domain researcher and source transfer

- Silver and Veness' POMCP combines belief-state Monte Carlo updates with MCTS using only a black-box simulator. Transfer: sample full hidden Scrabble worlds, but merge decision nodes by public observation. Assumption: the simulator's transition and observation model is correct; Scrabble has exact tile conservation, so this part is checkable. Smallest experiment: a finite low-bag fixture where exhaustive information-set values are computable. Source: https://proceedings.neurips.cc/paper_files/paper/2010/hash/edfbe1afcf9246bb0d40eb4d8027d90f-Abstract.html.
- Cowling et al.'s BAI-MCTS selects a root action with a best-arm procedure and then descends through confidence-guided representative leaves. Transfer: combine public-information action nodes with adaptive sampling deeper in the rollout tree, rather than spending equal full rollouts per root move. Its guarantees assume the paper's tree/value confidence construction; those guarantees do not automatically cover Scrabble's hidden-state observation tree. Source: https://papers.neurips.cc/paper/7075-monte-carlo-tree-search-by-best-arm-identification.pdf.
- OpenSpiel lists IS-MCTS as implemented but lightly tested, a reminder that information-set node semantics and strategy-fusion controls need explicit tests. Source: https://openspiel.readthedocs.io/en/latest/algorithms.html.
- Macondo's implementation notes describe GADDAG move generation, shallow endgame solving, and greedy completion beyond its default three-ply limit; they also call out cancellation of simulations/search through Go contexts. Transfer: use the existing native move generator, and make wall-deadline cancellation a parent-enforced invariant after M682's cooperative deadline was insufficient. Source: https://domino14.github.io/macondo/howitworks.html. No Macondo code is copied.

### D. Algorithm inventor

Candidate: public-observation MCTS. Each node key contains board, scores, side to move, our visible rack, bag count, consecutive-zero state, and public history; it excludes the opponent rack and bag order. Sample a hidden physical tile assignment at the root, simulate a legal root action, the frozen reply policy, and subsequent draw/observation transitions. Statistics for the same public node/action are shared across determinizations. Select the root action by the shared node's estimated information-state value. A tiny exact solver supplies reference action values; a rollout-count-matched determinization selector is the control. This is structurally different from M682's independent per-action scenario sequences and M681's exhaustive public-root policy enumeration.

### E. Experimental scientist

First require exact observation-key and transition parity on tiny exhaustive worlds, including duplicated tiles, blanks, root refill, opponent go-out, and bag exhaustion. Then establish fixed-wall feasibility on fresh local NWL23 roots. Split by seed before evaluating any exact/reference values. A development result is informative only with adequate exact-oracle overlap and at least 10 valid roots; heldout values stay closed behind a frozen development gate. Any disagreement between two independent value implementations invalidates the run.

### F. Performance engineer

M682 spent 551.9 seconds attempting five selected roots and could complete only two exact value sets. M683 should not inherit that wall behavior. Run each root in a killable worker with a parent monotonic deadline; persist root status before starting the next; instrument state reconstruction, move generation, exact value, and rollouts separately. Keep the rollout budget equal in wall-clock time and report completed simulations, rather than asserting equal strength from equal call counts. Use native move generation and reuse only public-state-safe caches.

## Candidate comparison and selection

| Primary family | Hypothesis and falsifiable prediction | Evidence, information value, potential, cost, uncertainty |
|---|---|---|
| **Search structure and endgame solving** | Public-observation MCTS will reduce information-set action regret versus independent determinization selection at equal wall time, while passing exact small-world parity. | M675 found a local clairvoyance gap; M681's exact method failed feasibility, leaving a tractable approximate-search region unexplored. Highest potential and information gain; high implementation/compute cost; high transfer uncertainty. |
| **Belief state, rack inference, and hidden-information modeling** | A corrected exact low-bag action-conditioned posterior will improve heldout rack-composition log score over the current fixed particle posterior on fresh Macondo games. | M638 showed a small high-bag calibration gain; M680 corrected the old-rack prior and passed local runtime but its external collection failed before prediction. High information value and medium-high potential; medium-high collection/runtime cost; medium-high uncertainty. This must be independently preregistered and cannot reuse M680's partial stream. |
| **Compute allocation, sampling, and metareasoning** | Cost-aware root sampling under a parent-enforced wall deadline will spend more completed simulations on decisions whose actions are close in value than equal calls, improving exact decision regret per second. | M682 never reached its cohort gate; exact oracle overruns prevented allocator evaluation. Directly relevant but its target reference remains expensive. Medium potential, high diagnostic information, medium-high cost, high uncertainty. A new compute-family test would make the streak 2, requiring the following substantive experiment to switch family. |

**Selection: Search structure and endgame solving.** The slate chooses M683 public-observation MCTS. It is grounded in M675's tested information gap and changes the search representation, not just its allocation constants. The first implementation task is Tier 1 observation-key and exact transition tests plus a killable worker wrapper; no production integration or strength claim. Freeze fresh local roots and exact-oracle overlap rules before any M683 values. M682's two completed development roots may inform only this hypothesis; they are not M683 evaluation data.
