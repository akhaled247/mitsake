# M-254 survey: information-set Monte Carlo tree search for hidden racks

## Motivation

EX-241's compact CFR+ response game lost on the exploration confirm and its action abstraction compressed each hidden-rack response to a score band. The treatment spent nearly all of 6,000 ms per move but did not improve the matched EX-182 control. Do not tune its regret update, information-set key, or strategy sampler. The next package will test a different hidden-information search architecture.

## Mechanism

Cowling, Powley, and Whitehouse's Information Set Monte Carlo Tree Search builds one tree over information sets instead of an independent perfect-information tree per determinized world. Each iteration samples one determinization and restricts traversal to actions available in that world, while statistics are shared at information-set nodes. Their single-observer ISMCTS uses an availability count in the UCB exploration term for action sets that vary by hidden state; this avoids overexploring a rare action merely because it is available on few visits. The paper describes both the strategy-fusion risk of ordinary determinization and the subset-armed bandit treatment for legal actions that vary with a hidden hand. [Cowling, Powley & Whitehouse (2012), *Information Set Monte Carlo Tree Search*](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf).

## Scrabble transfer and EX-242 package

The opponent rack determines which legal replies exist, while the board and played word are public. EX-242 will sample a consistent opponent rack per iteration, traverse a compact root-play → rack-legal opponent response → root counter tree, and share action statistics across sampled racks at the same public observation history. At opponent nodes, the sampled rack restricts the available responses; the availability-adjusted UCB score uses the number of visits on which each response was legal. Public move identity is the action key, and resulting nodes are keyed by public board/action history. Root decisions use a common tree across determinizations rather than independently optimizing each hidden-rack world.

To bound branching, the frozen local response set consists of the top four score replies plus the best static-equity reply when distinct. A fixed number of iterations (bounded by the 6,000 ms cap) samples hidden racks and moves through the tree; leaf values use the existing legacy depth-2 spread evaluation after the immediate root counter. The engine chooses the root action with the most visits, with mean value as a tie-break. Default remains off. The treatment is compared with EX-182 at the same exploration cap and the unchanged hasty-cgp non-collapse guardrail. No rung promotion follows from these exploration panels.

## Limits and provenance

ISMCTS shares statistics over a public-history abstraction but does not solve Scrabble's full extensive-form game. The top-five response set can omit tactical replies; average values and UCB exploration can remain noisy with low iteration counts. The package must report iterations, root visits/value, response availability counts, rack-world coverage, cap hits, and actual search time. This is not a CFR retune, root-only PUCT allocator, or posterior update.

The algorithm and availability correction are adapted from the published mechanism above. The paper is copyrighted; no source code or text is copied into the implementation. EX-228/229 root-only PUCT, EX-222/230 rack inference, EX-234 board-bingo stratification, EX-237 RAVE, and EX-241 CFR+ are documented boundaries and will not be retuned here.
