# M-252 survey: regret minimization over hidden-rack response trees

## Question

EX-240's complete-game determinization treatment used one fixed static-equity policy for both players and did not beat the same-budget EX-182 control. The next package should model how a strong responder chooses among legal moves when its rack is hidden, rather than treating one deterministic rollout policy as the opponent.

## Mechanism studied

Counterfactual Regret Minimization (CFR) represents hidden-information sequential games as information sets and accumulates action regret at each information set. The central result is that minimizing counterfactual regret at each information set bounds overall regret, and the average policy approaches equilibrium in two-player zero-sum self-play. In Scrabble, the opponent's rack is private information: after our move, their response action is conditional on that rack, while our root move must use the public information available before the rack is revealed. [Zinkevich et al., NIPS 2007](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf).

The full tree is too large to solve per turn. Monte Carlo CFR (MCCFR) samples chance and/or opponent actions while keeping regret updates unbiased in expectation. External sampling traverses the acting player's available actions and samples chance and opponent actions; outcome sampling follows one trajectory. [Lanctot et al., NIPS 2009](https://www.cs.cmu.edu/~kwaugh/publications/nips09b.pdf). OpenSpiel's Apache-2.0 CFR implementation documents the practical loop: derive a regret-matched policy, evaluate values, update counterfactual regrets, and use the iteration-average policy. [OpenSpiel CFR implementation](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/cfr.py).

## Transfer to Mitsake

EX-241 will build a compact, depth-limited imperfect-information response game at each root decision:

1. Public root actions are the 12 `equity_score_union` candidates.
2. Chance samples a uniform opponent rack without replacement from unseen tiles and an independent residual draw order.
3. After observing the chosen root play and its own rack, the opponent chooses among an abstracted legal response set: the four highest-score replies and the best static-equity reply if it is not already present. If there is no play, pass/exchange follows the existing transition rules.
4. The leaf utility is the existing depth-2 legacy spread value after that response and a best immediate root counter, so the package learns a response strategy over the same shallow value family without changing the official evaluation or EX-223 constants.
5. An external-sampling regret solver updates root-action regrets and rack-conditioned opponent-response regrets within the 6,000 ms exploration cap. The engine samples its move from the accumulated average root strategy; an uninitialized or incomplete solve falls back to the ordinary EX-182 top-equity root.

The hypothesis is that a regret-matched response policy will spend search on root moves that remain strong against rack-conditioned tactical replies, improving decisions against nested Monte Carlo opposition. The adaptation is exploratory: the local action abstraction and depth-2 utility do not inherit CFR's full-game equilibrium guarantee. CFR guarantees do not imply a stronger one-shot Scrabble move against Macondo simming.

## Prior work and boundaries

- EX-222's diffuse posterior and EX-230's counterfactual move-choice filter are rejected as primary mechanisms; this package does not update a posterior from observed plays.
- EX-215/216's stochastic top-K reply overlays are closed. EX-241's primary mechanism is information-set counterfactual regret updates with a root strategy shared across hidden racks, not sampling a fixed reply distribution.
- The old fixed-policy full-game rollout package (EX-240) remains rejected as a strength hypothesis; EX-241 returns to shallow response values with a distinct decision rule.
- MCCFR theory applies to a specified extensive-form game. Its bounds do not directly cover our sampled action abstraction, finite per-move cutoff, or one-shot policy use. EX-241 must report solver iterations, average root entropy, action coverage, fallback rate, and actual compute.
- Implementation will be an independent Rust rewrite of the algorithm from the papers. No OpenSpiel code or Macondo GPL source will be copied.

## References

1. Martin Zinkevich, Michael Johanson, Michael Bowling, and Carmelo Piccione. “Regret Minimization in Games with Incomplete Information.” NIPS 2007. https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf
2. Marc Lanctot, Kevin Waugh, Martin Zinkevich, and Michael Bowling. “Monte Carlo Sampling for Regret Minimization in Extensive Games.” NIPS 2009. https://www.cs.cmu.edu/~kwaugh/publications/nips09b.pdf
3. Google DeepMind OpenSpiel. Python CFR algorithm implementation, Apache-2.0. https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/cfr.py
