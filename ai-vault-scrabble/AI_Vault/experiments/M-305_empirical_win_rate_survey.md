# M-305 — direct empirical win-rate selection survey

**Date:** 2026-11-06. **Rung:** 13 remains blocked. **Status:** selected for EX-275.  
**After EX-273/274:** TTTS allocation failed compute matching; parallel lane generation was slower and crushed. Both paths are closed as primary interventions.

## Mechanism and source

The Macondo `WinningPlay` mechanism described in the 2026-10-28 M-218 addendum ranks simulated candidates by win probability, using equity only to break close/tied rates. Go Monte Carlo engines likewise estimate action quality from sampled win outcomes; see Silver et al., *Mastering the Game of Go without Human Knowledge* (Research Index R-48). These are mechanism references only; no GPL Macondo source, model, table, or Go code is copied.

EX-223 already tested a different estimator: it transformed the **mean** legacy spread estimate through a normal-CDF margin model, with sigma/tempo/saturation constants frozen. EX-275 will not adjust those constants or use that mapping. It will count the observed Bernoulli outcomes in the existing rollout sample directly: `p_hat = wins + 0.5 × draws`, divided by completed trials, where each outcome is the sign of `initial_spread + sampled_trial_value`. Ties are split evenly; mean spread breaks exact probability ties. This is a nonparametric estimator over the full sampled return distribution rather than a fitted conversion of its mean.

## Local feasibility and limits

The Rust depth-2 evaluator already retains per-candidate `trial_values`, including completed depth-1 fallback values, so the empirical rate needs no additional sampling or likelihood fit. Existing `win_prob` code can remain unchanged and default-off; EX-275 introduces an explicit `empirical_win_prob` objective so the tested mechanism is isolated and auditable. Use identical candidate count, trial count, cap, rack draws, and transition in treatment/control. Report actual compute and cap hits: empirical rates may be noisy with 64 trials and could overvalue a move with a small sample advantage.

The promotion court remains the frozen EX-182 spread objective. A screen/confirm on the 6,000ms exploration court can only motivate a fresh EX-182 adoption confirm; it cannot clear rung 13.
