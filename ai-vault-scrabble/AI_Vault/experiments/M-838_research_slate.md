# M838 three-family slate after M837

**Date:** 2026-11-22. M837's low-branch tail-risk support overlay changed support but changed no selected action on six fresh roots. Retire that exact overlay and budget; do not tune on its positions or worlds.

| Candidate | Primary family | Evidence and smallest discriminating experiment | Impact, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Information-set Monte Carlo tree search (selected)** | Search structure and imperfect-information planning | M617/M618 established that strategy fusion can reverse a tiny hidden-state decision; M742's exact sequence-form solve passed finite-tree oracle checks but its Scrabble adapter hit the 20s parent cap before producing values. Implement a fresh, bounded Information-Set MCTS toy-tree solver whose statistics/actions are keyed by player information state, then compare root regret and illegal information leakage against exact shared-policy enumeration and determinization search across generated finite games. | High potential to remove strategy-fusion bias without compiling a full sequence-form LP; moderate implementation cost, high statistical/algorithmic uncertainty. A synthetic pass only justifies a new local Scrabble feasibility test. |
| B. Fresh opponent-action model with action-set complexity | Opponent action/reply policy | M565 confirmed all-legal static-equity T4 action likelihood over score-softmax by +0.483 nats/play (game-cluster CI [+0.301,+0.655]); M615's stationary archetype mixture missed its +0.02 development point, and M602's direct T4 reply integration was harmful and costly. Test a genuinely new, action-set-conditioned likelihood on independent observed decisions, not hypothetical rollouts. | Could improve hidden-state inference, but local collection/model transfer risk is high; do not reuse M565/M615 data as confirmation. |
| C. Exchange-aware hidden-rack posterior | Belief state and rack inference | M835 verified exact transition math under a uniform exchange-choice prior. M836's exploratory, unfrozen synthetic output suggested policy sensitivity; no valid robustness conclusion. A fresh cross-policy model would require a new simulation design and later local observed-rack validation. | Useful if exchange actions carry rack evidence; evidence so far is mathematical only and the direct synthetic result is quarantined. |

## Selection and mechanism distinction

Select A for a Tier-1/2 synthetic feasibility test. M742 optimized a sequence-form solve over an explicitly compiled sampled-history tree; M838 instead tests incremental information-set node sharing with bandit search. The causal hypothesis is that shared information-state statistics force one action policy across hidden states with identical observations, while avoiding the expensive full-tree LP compilation. This does not guarantee equilibrium quality or prevent all forms of strategy fusion; exact policy regret on generated trees is the falsifier.

## External research transfer

- Cowling, Powley & Whitehouse (2012), *Information Set Monte Carlo Tree Search*, describes ISMCTS variants that select through information-set nodes under sampled determinizations. The useful transfer is shared action statistics at the acting player's information set; its original domains and empirical results do not establish Scrabble performance: <https://eprints.whiterose.ac.uk/id/eprint/75048/>.
- OpenSpiel documents that its ordinary UCT implementation has no special handling for imperfect information. This is an implementation-level reminder to use explicit information-state keys rather than ordinary perfect-state MCTS nodes: <https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/algorithms/mcts.h>.
- Strategy-fusion mitigation is the target, not a claim that ISMCTS is unbiased or converges to a Nash equilibrium. No source code is copied; the reference implementation will be written independently with attribution.

No NWL23 file, Macondo process, game seed, or production agent is required for the initial test. Keep all prior constraints and promotion gates.
