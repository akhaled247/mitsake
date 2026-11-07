# M-236: Go search allocation transfer

## Survey result

EX-227's chess-derived time policy was crushed (screen mean **−45.0**, 95% CI **−111.14..+21.14**). Its root cap policy saturated at 1,800 ms for every screen depth-2 decision, so the tested transfer did not use its position features to distinguish budget. The next package changes which candidate receives each rollout under the same 1,200 ms cap.

Kocsis and Szepesvári's *Bandit Based Monte-Carlo Planning* introduces UCT, applying upper-confidence bandit selection to Monte Carlo planning ([paper PDF](https://aima.eecs.berkeley.edu/~russell/classes/cs294/s11/readings/Kocsis%2BSzepesvari%3A2006.pdf)). Silver et al.'s AlphaGo paper combines rollout search with policy priors and a PUCT-style action selection rule ([Nature/Google Research](https://research.google/pubs/mastering-the-game-of-go-with-deep-neural-networks-and-tree-search/)).

## Transfer to Scrabble

Treat the depth-2 root candidates as arms. Use static equity as a fixed prior, then allocate the existing maximum of 96 sampled-rack rollouts by a prior-guided upper-confidence rule over observed spread values. Ensure one initial sample for every candidate; stop at the same 1,200 ms cap. This is distinct from EX-209 sequential halving: PUCT repeatedly selects one candidate from its running mean and prior bonus, rather than eliminating half the candidates in rounds.

The constants, prior temperature, initial visits and stopping rule are frozen in EX-228. No source code or Go data is copied.
