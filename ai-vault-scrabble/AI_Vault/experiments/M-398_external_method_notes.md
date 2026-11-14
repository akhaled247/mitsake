# M-398 external method transfer notes

## Yang & Nelson (1989), common random numbers + multiple comparisons with the best

Source: Wri-Ning Yang and Barry L. Nelson, ?Optimization Using Common Random Numbers, Control Variates and Multiple Comparisons with the Best,? Winter Simulation Conference 1989. https://informs-sim.org/wsc89papers/1989_0057.pdf

Mechanism: simultaneous interval estimates compare each design against the best of its competitors; common random numbers induce paired contrasts and can lower variance. Their guarantees use a balanced one-way simulation model and prespecified simultaneous inference.

Transfer: M-398 evaluates the protected incumbent and three finalist challengers on the same six residual draw worlds, then gates displacement using paired differences. Because n=6 and Scrabble rollout returns may be skewed/non-normal, the studentized bound is only a development heuristic; no finite-sample guarantee is claimed.

Smallest test: for each selected root, compare the unconditional final-mean choice with a challenger that must clear a conservative paired lower-bound gate; assess both on a separate 64-world holdout.

## Bubeck, Wang & Viswanathan (2013), multiple identifications

Source: ?Multiple Identifications in Multi-Armed Bandits,? ICML/PMLR 28, 258?265. https://proceedings.mlr.press/v28/bubeck13.html

Mechanism: successive accepts and rejects target the top-m set rather than only the single best arm. The paper studies stochastic bandit feedback and finite-budget arm identification.

Transfer: the protected method first screens a finite candidate set and then identifies four finalists. A future structural variant could identify a statistically plausible finalist set instead of always forcing a fixed three challengers. M-398 isolates only the final displacement gate to avoid changing multiple mechanisms at once.

## Wang, Tzeng & Proutiere (2023), fixed-budget large-deviation analysis

Source: ?Best Arm Identification with Fixed Budget: A Large Deviation Perspective,? arXiv:2312.12137. https://arxiv.org/abs/2312.12137

Mechanism: analyzes adaptive sampling allocations and proposes Continuous Rejects, which may reject arms at any round based on empirical gaps. The theory assumes independent arm rewards in a one-parameter exponential family.

Transfer limit: our candidate values share sampled worlds, so arm returns are intentionally correlated; their independence-based bounds do not transfer directly. The useful design idea is to let evidence about gaps control accept/reject decisions, while estimating those gaps with paired common-world differences.

## M-398 falsifiable prediction

On M-396 development roots, a paired, conservative finalist displacement gate will reduce 64-world regret by at least two points relative to unconditional final-mean selection under the same 96-call scout budget. This development replay cannot confirm general strength; new roots are required.
