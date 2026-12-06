# M922 disposition: rack-posterior diagnostic

The 20-game NWL23/Macondo v0.13.9 cohort passed the preregistered integrity checks. M921’s retired seeds and outputs were not reused. Analysis completed once; promotion is false by design.

## Registered results

- **Rack-presence Brier improvement (uniform minus posterior):** −0.00273 per eligible state, paired by game (n=20); two-sided 95% CI [−0.00424, −0.00122], one-sided 95% lower bound −0.00397. Negative values favor the uniform prior; the posterior was significantly worse on the primary endpoint.
- **Decision-value bridge (posterior minus uniform):** +0.478 points/game over the registered 80 positions; paired 95% CI [−2.243, +3.199], one-sided 95% lower bound −1.770. The positive estimate is inconclusive.
- **Coverage and inference cost:** 211 labeled states in 20 games; 204 posterior updates and 36 fallbacks (15%). Mean inference time was 120 ms per search decision, p95 501 ms; mean total inference time was 1.44 s/game, p95 2.39 s/game. Thirteen of 240 calls exceeded 500 ms: 12 returned `inference_budget_exhausted`, and one completed update took 1.598 s.
- **Posterior rack diagnostics:** MAP full-rack accuracy 11.3% over 195 scored states.

## Disposition

The preregistered advancement gates failed: the primary predictive lower bound was below zero, the decision-value lower bound was below zero, and the nominal 500 ms/update budget was exceeded. Do not run a competitive screen or promote this posterior. Retain the uniform model as the tested baseline. Any future rack-inference candidate needs a materially justified method, a corrected hard deadline, and fresh preregistered data; these observations are closed to tuning.
