# M-397 ? protected-incumbent replay gate failed

## Result

The corrected runner analyzed the pre-registered M-396 public trace after M-310 passed. It completed 33 of 40 roots; seven hit the 120-second worker cap and were killed/reaped within 0.06 seconds. There were zero integrity or implementation errors, and no retries. The minimum 30-root rule was met.

Protected minus narrow mean holdout regret was **+4.847 points** (root-bootstrap 95% CI **[+2.141, +7.861]**). Mean narrow regret was 2.685; mean protected regret was 7.532. The registered signal required mean <= -1 with upper CI below zero, so it failed in the adverse direction. Descriptively, the protected policy selected a challenger on 54.5% of completed roots; this is not an independent hypothesis test.

## Interpretation

On this previously unanalyzed fresh-position cohort, the 96-call protected-incumbent schedule selected worse moves than narrow12 on the independent 64-world holdout. This is meaningful diagnostic evidence against this exact scout/finalist allocation. The cohort is reused-state exploratory evidence because M-396?s runner failed before evaluator calls; it is not independent confirmation. There is no game-strength inference, no champion/default change, and no EX-182 promotion result.

The high regret and challenger selection rate are consistent with noisy challengers displacing a better core move after only three scout worlds and six finalist worlds. That explanation is a hypothesis, not established causality. M-397 did not preserve per-move identities or full candidate values, so it cannot isolate which challenger or root phase caused the loss. Seven roots also exceeded the 120-second analysis budget, showing substantial state-dependent evaluator cost.

## Next experiment

Use M-396 positions only as development data to compare a confidence-gated challenger displacement rule against the frozen narrow12 baseline. Require paired common worlds and a predeclared one-sided uncertainty criterion before a challenger can replace the incumbent. Use a new discovery RNG namespace and never reuse M-397 holdout returns. Any claim needs a separate fresh-root cohort and the unchanged competitive-strength court.

Artifacts and SHA-256 provenance are in the adjacent analysis JSON, progress journal, and M-397 input freeze.
