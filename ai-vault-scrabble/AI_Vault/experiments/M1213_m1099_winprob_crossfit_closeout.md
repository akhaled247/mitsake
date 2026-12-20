# M1213 M1099 win-probability cross-fit closeout

**Verdict: EVIDENCE AGAINST CALIBRATION. Reject this fitted surface for integration; no production evaluator or default changed.** On 486 actor-public Mitsake decision states from 40 integrity-passed M1099 games in 20 seat-swap seed clusters, the unchanged M743 three-parameter probit fit was evaluated with leave-one-cluster-out cross-fitting against the fixed `tau=8, alpha=18, beta=8` surface.

| Metric, fitted minus fixed | Mean per-cluster delta | 95% cluster bootstrap |
|---|---:|---:|
| Log loss (primary; lower is better) | +0.02255 | [+0.00590, +0.04321] |
| Brier loss (guardrail; lower is better) | +0.00798 | [+0.00269, +0.01374] |

Both intervals are wholly adverse. Every leave-one-cluster-out fit drove `alpha` to its lower bound of 5, consistent with overconfident variance estimates on this small development panel. This is a retrospective predictive diagnostic on previously reported M1099 games, not a fresh confirmation or strength result. Do not tune on these folds.

Integrity checks passed: 40 complete games, 20 clusters with both seat swaps, 486 public search states, public margins matched the recorded search spread, and no hidden rack or bag information entered the model. An independent recomputation from the raw turn/game logs and frozen fold coefficients exactly reproduced both means and bootstrap intervals.

Artifacts: `M1213_m1099_winprob_crossfit_preregistration.md`, `M1213_m1099_winprob_crossfit_results.json`, and runner `mitsake/scripts/m1213_m1099_winprob_crossfit.py`. Input hashes are recorded in the JSON. No M743 seed or partial M743 output was used; no match seeds were reserved or replayed.
