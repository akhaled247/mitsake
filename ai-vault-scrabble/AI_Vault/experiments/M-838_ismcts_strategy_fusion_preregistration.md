# M838 preregistration: bounded ISMCTS strategy-fusion witness

**Date:** 2026-11-22. **Primary family:** search structure and imperfect-information planning. **Stage:** synthetic algorithm diagnostic; no Scrabble corpus, Macondo, or seeds.

## Hypothesis

Information Set Monte Carlo Tree Search with action counts/value statistics keyed by the acting player's observation history will avoid the specific strategy-fusion error of perfect-information determinization on a finite hidden-state decision tree, while retaining correct behavior when the hidden state is revealed or its prior is asymmetric.

This is not a claim that ISMCTS is unbiased, converges to equilibrium, or improves Scrabble strength. The target is a minimal algorithmic distinction from M742's sampled-history sequence-form compiler: ISMCTS incrementally shares action statistics across indistinguishable states and does not build or solve a full LP.

## Frozen finite game family

Two-stage one-player decision tree with hidden binary state `H` drawn at chance, a root choice `EXIT` or `CONTINUE`, and a second guess `G in {0,1}` after `CONTINUE`. The second decision's information key omits `H` unless the registered revealed-state condition applies. `EXIT` pays +0.25; `CONTINUE` pays +1 for a correct guess and -1 otherwise. Compare:

1. **Ambiguous balanced state (primary witness):** P(H=0)=P(H=1)=0.5; the exact shared-policy optimum is EXIT (+0.25), while perfect-information determinization falsely values CONTINUE at +1.
2. **Ambiguous skewed state:** P(H=1)=0.75; exact shared-policy optimum is CONTINUE with guess 1 (+0.5).
3. **Revealed state:** the second decision observes H; exact optimum is CONTINUE (+1).

The hidden-state draw is sampled independently at the start of every simulation. ISMCTS uses one root tree and one shared second-stage node for the ambiguous states; the perfect-information determinization control keys second-stage nodes by H. Both use the same UCB1 constant, simulation count, reward, prior sampler, and root action rule. Final move is the root arm with highest empirical mean, with deterministic EXIT tie-breaking.

## Procedure and resources

- Implement both algorithms independently in a small research-only module; use no external code.
- Exhaustively compute exact shared-policy action values as the oracle.
- Run 32 independent algorithm seeds per condition, 10,000 simulations per run. Keep algorithm RNG streams independent and deterministic.
- Primary witness metric: fraction of runs selecting the exact shared-policy optimal action. Also report mean root-arm estimates and confidence intervals over algorithm seeds as descriptive Monte Carlo diagnostics.
- Hard pass gates: ambiguous balanced ISMCTS selects EXIT in >=30/32 runs; determinization selects CONTINUE in >=30/32; ISMCTS selects the exact action in >=30/32 for both skewed and revealed controls; no decision node is indexed by hidden H unless revealed; all values finite; total runtime <=60s.
- Any failure of a directional gate falsifies this implementation/hypothesis at the registered simulation budget. An information-key violation or value mismatch is a correctness failure and invalidates the run.

## Implementation and interpretation boundaries

Keep the prototype isolated from production and all real Scrabble data. No default, champion, official seed, Macondo helper, or NWL23 use. A pass authorizes only a new preregistered feasibility test on a fresh local public Scrabble fixture; it does not authorize a strength panel. A failure should diagnose whether information-set sharing, UCB convergence, or this tiny game shape caused the result; do not increase trials and rerun the same outputs as a confirmation.

## Source transfer

Cowling, Powley & Whitehouse (2012), *Information Set Monte Carlo Tree Search*, describes selection at information-set nodes across sampled determinizations. Transfer is limited to that shared-statistics mechanism; no code is copied: <https://eprints.whiterose.ac.uk/id/eprint/75048/>. OpenSpiel's ordinary MCTS header explicitly says it has no special handling for imperfect information, reinforcing the need for a distinct keying design: <https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/algorithms/mcts.h>.
