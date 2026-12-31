# E03 learned score-sacrifice guard: predeclared development panel

**Freeze before panel outcomes.** Model fitted on disjoint fresh synthetic 3-ply
prefixes seeds `996000001–996000808` (800 roots, 370 native BASE guard
disagreements); validation seeds `997000001–997000306` (300 roots, 149
disagreements). Features are public choice-time values: score gap, KLV leave
delta, base mean gap, turnover delta, bingo flag, bag fraction, margin
fraction, opponent rack fraction, exposure delta, leave length delta, vowel
balance of challenger leave, blank-kept flag. Logistic L2 model with
standardized features; frozen threshold `p >= 0.35` (validation: 20/149 = 13.4%
override rate, 55.0% precision, mean label diff +0.488 overridden vs -5.764
kept).

Policy is opt-in/default-off `learned_score_sacrifice_guard=True`; only applies
at `bag >= 20` to native BASE pre-guard challengers with raw score below the
equity-top play; outside support/mismatched native estimates fall back to the
unchanged guarded incumbent. Mandatory guard/legality/endgame behavior is
unchanged when disabled.

**Panel scope:** 160 clusters is not feasible in this cycle; prospectively fix
the largest feasible fresh-local panel at **40 seat-swapped clusters** (80
games/arm), seeds `998000001–998000040`, matched 5,000 ms decision and SIU
clocks, eight-cluster safe batches. With conservative paired SD 0.44 this gives
80%-power MDE = 2.8*0.44/sqrt(40) = **0.195 MP**. Gate: all clusters completed;
delta MP >= +0.02 with paired 95% bootstrap CI lower >0; spread delta >=0;
clocks clean; eligible guard-veto override activation >=10%; zero fallbacks not
required but reported. No official seeds, defaults, or promotion.
