# M549 descriptive posterior state-dependence review

**Classification:** exploratory description of already evaluated cohorts; no significance tests or tuning.

M545 had 5/5 positive LiftBits (median +0.460 bits); M548 had 5/9 (median +0.090). Across all 14 fixed states, 10 were positive. This pooled fraction is descriptive only; it does not rescue M548's failed independent replication gate. All 14 calls expired their 3s decision context.

| Descriptor vs LiftBits | Spearman rho (n=14) |
|---|---:|
| sim_count | +0.525 |
| infer_seconds | -0.029 |
| log10_posterior_racks | -0.152 |
| bag_count | +0.067 |
| prior_search_tiles | +0.112 |
| true_leave_length | -0.112 |

The strongest descriptive association was lift with completed mini-simulation count (rho +0.525); inference wall time alone was near zero (-0.029), as were bag count (+0.067) and posterior support size (-0.152). With only 14 points, this is a hypothesis seed, not evidence of a moderator. It suggests a controlled within-state deadline comparison: does allowing more inference mini-sims improve true-leave probability on the same states?

All frozen inputs match. Raw analysis is `M-549_posterior_state_dependence.json`; no new seeds, engine changes, or defaults.
