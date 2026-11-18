# M625 source audit: simultaneous finite-horizon Hoeffding leader certificate

**Primary family:** Compute allocation / metareasoning.

## Transfer

Howard, Ramdas, McAuliffe, and Sekhon's primary paper, [“Time-uniform, nonparametric, nonasymptotic confidence sequences,” Annals of Statistics 49(2), 2021](https://doi.org/10.1214/20-AOS1991), develops confidence sequences valid uniformly over repeated looks under explicit martingale, sub-Gaussian, or Bernstein assumptions. It explains why fixed-time intervals should not be read repeatedly as though only one look occurred. The paper also emphasizes that stronger coverage requirements can widen intervals and cost power.

M625 tests a simpler finite-horizon transfer: since Mitsake's diagnostic schedule has 13 known eligible looks and 12 bounded arms, Hoeffding intervals can be union-bounded over arms and looks. For X in [-1,+1], `P(|mean-μ| >= r) <= 2 exp(-n*r^2/2)`. Taking `r=sqrt(2 ln(2*12*13/alpha)/n)` makes the sum of all two-sided interval error probabilities <= alpha over the full schedule. If all intervals cover, a strictly separated best-arm certificate cannot select a suboptimal arm. This is a finite-schedule argument, not a generic infinite-horizon CS implementation.

## Assumptions and transfer limits

The simulated arms are independent, stationary, and bounded in [-1,+1], matching the source-level no-common-random-number design as a first approximation. In live Scrabble, rollout values are heterogeneous, non-binary, and possibly affected by model misspecification or RNG implementation; this simulation cannot validate those assumptions. The universal bound may be too conservative for 64 samples. The smallest useful test is the frozen three-gap Monte Carlo comparison in `M-625_look_adjusted_hoeffding_preregistration.md`, with M624's rule and fixed-budget selection as controls.

No paper code is copied. The algorithm is independently specified and implemented in a research simulator.
