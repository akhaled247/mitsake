# M739 preregistration amendment 01: exact synthetic oracle semantics

**Before implementation or any data access.** Clarify the Tier 1/2 synthetic gates so deterministic model recovery is not conflated with finite-sample recovery.

The deterministic `<=1e-6` generating-probability recovery assertion uses exact soft target distributions (the expected conditional log-likelihood) and a test-only zero-penalty solver invocation on a fixed full-rank design. It validates optimizer mathematics and prediction plumbing, not statistical performance. The frozen M739 real-data fit remains L2 `0.01` with the original fixed feature set.

The 100 generated choice-set Tier 2 fixture additionally samples one chosen alternative per set using a fixed PRNG and the frozen generating coefficients. On those finite sampled labels, the regularized fit must have greater aggregate heldout log likelihood than the uniform null on a separate deterministic set. No `1e-6` parameter/probability recovery tolerance is applied to finite sampled outcomes. This amendment resolves the preregistration's otherwise impossible implication that a finite random sample must recover exact population probabilities. All other gates remain unchanged.
