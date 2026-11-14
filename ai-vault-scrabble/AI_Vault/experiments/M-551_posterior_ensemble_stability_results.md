# M551 posterior ensemble stability results

**Classification:** opened-state Monte Carlo variance diagnostic; no strength inference.

All 45 inference calls across nine fixed states passed exact history parity; no process timed out. The inference contexts were mostly canceled by their fixed 3s deadlines (completeness is reported per call).

The registered two-part gate failed. Five-seed ensemble LiftBits were positive in 7/9 states, meeting the first condition, but exceeded the original M548 single-run LiftBits in only 5/9, below the required 7/9.

| Fixture | Five single-run LiftBits | Ensemble LiftBits | M548 single-run | Within-state SD |
|---|---|---:|---:|---:|
| seed20269718_game0 | +1.22, +0.07, +0.59, -0.54, +0.95 | +0.587 | +1.367 | 0.704 |
| seed20269719_game1 | +0.09, +1.83, +0.45, +1.81, -0.05 | +1.065 | +0.611 | 0.926 |
| seed20269720_game2 | +0.40, +0.95, +0.29, +0.23, -0.35 | +0.362 | +0.294 | 0.463 |
| seed20269721_game3 | +1.18, +0.43, +0.03, +0.26, +0.05 | +0.458 | -0.023 | 0.471 |
| seed20269722_game4 | -2.43, +3.25, -1.58, -2.79, +1.37 | +1.354 | -0.831 | 2.631 |
| seed20269723_game5 | +0.50, +0.44, +0.71, -0.51, +1.39 | +0.630 | -0.986 | 0.682 |
| seed20269724_game6 | +0.10, -1.11, +0.12, +0.17, -0.23 | -0.120 | -0.115 | 0.540 |
| seed20269725_game7 | +0.27, -1.45, +0.48, -0.10, -1.01 | -0.182 | +0.748 | 0.834 |
| seed20269726_game8 | -0.04, +0.13, +0.00, +0.00, -0.01 | +0.018 | +0.090 | 0.067 |

Independent seeds changed the sign of true-leave LiftBits in 8/9 states; median within-state SD was 0.682 bits, with the largest variability in a state whose five estimates ranged from -2.79 to +3.25 bits. This confirms substantial Monte Carlo variation in at least some states. The five-run mixture did not meet its registered per-state improvement criterion, so this diagnostic does not establish that an ensemble is a useful policy. It also costs five inference runs per state and does not assess move quality.

Conclusion: single posterior estimates can be noisy, while averaging probabilities may stabilize some states but does not reliably improve every state under this cohort. No fixed-budget increase or production change is justified. New candidates require held-out data and action-level evaluation.
