# M477: diagnostic-only audit of deadline-truncated rack posteriors

## Motivation and question

M476 retained the M406 rule that discards all partial likelihoods when the 500ms native batch times out. M476 produced 10 such fallbacks across 53 posterior updates. Before considering any algorithm that reuses partial weights, determine whether the completed prefix is informative or compute-censored relative to the same fixed 64-rack proposal sequence.

Question: on frozen development states, does a deadline-truncated weighted prefix estimate the full-64 posterior more closely than the unweighted prefix proposal, and how does that depend on state and number of completed rack likelihoods?

No partial result from M477 may be used by `SearchAgent`. No game-strength, promotion, or current-model conclusion follows from this diagnostic.

## External mechanism transfer

- Agarwal, Vats, and Elvira, *A Principled Stopping Rule for Importance Sampling* (2021): stopping should depend on variability of the quantity being estimated; conventional weight-only ESS does not capture all multivariate estimation error. Scrabble transfer: evaluate the posterior's effect on the vector of root-action values, not just rack-weight concentration. Source: https://arxiv.org/abs/2108.13289.
- Murray, Singh, and Lee, *Anytime Monte Carlo* (2021): real-time truncation can create length bias when computation time depends on sampled state. Scrabble transfer: test whether rack-likelihood runtime predicts rack proposal features/likelihood before salvaging any truncated batch. Source: https://doi.org/10.1017/dce.2021.6.
- These sources motivate measurement only. No source code is copied and no statistical guarantee is claimed for the proposed diagnostic.

## Frozen inputs and procedure

- Reuse only the five M403 development states selected from M402 control seed 20267100. Trace SHA-256: `3b5e6370bd4705a0d7fb9a2d20eb994af3a9966db8da1322b0898b185efe94a1`. M310 audit SHA-256: `2ab584e27406a060b4b8a4b345be879f2c44eefaed01e3367e05eb518bf684f2`.
- For each state and five fixed proposal RNG streams, evaluate the same ordered 64 rack proposals twice: once with the unbudgeted full-64 native likelihood, once with the existing 500ms deadline-aware native call. Proposal seed and order are paired; state selection and repetitions are fixed before execution.
- Add an opt-in diagnostic return field for the already computed partial weighted posterior and unweighted proposal prefix. It must remain `updated=false` with `fallback_reason=inference_budget_exhausted`, and all `SearchAgent` callers continue to fall back to uniform. No production option or default is added.
- Compare each partial weighted prefix and the corresponding unweighted proposal prefix to the full-64 weighted posterior, using total variation distance over the shared rack support. Also report completed proposal count, unique rack count, ESS, runtime, and whether weighted prefix is closer than unweighted prefix.
- Run one excluded warmup pair per state, then five measured paired streams per state. No new game seeds; M403 inputs are development-only.

## Hypothesis and falsification

H1: in the previously identified high-cost state, some deadline-truncated weighted prefixes contain usable likelihood signal: weighted-prefix total variation to full-64 is lower than unweighted-prefix total variation in at least four of five measured streams, with at least four completed proposals. On the four ordinary states, the 500ms call should complete all 64 or produce no partial to assess.

H1 is falsified if the high-cost state has fewer than four usable partial samples in at least four streams, or weighted-prefix distance is no lower than unweighted-prefix distance in at least three of five streams. If results are mixed, classify the diagnostic as inconclusive. Any invariant/privacy error or any accidental use of the partial return in live search invalidates the run.

Even a positive diagnostic authorizes only a separately registered, output-aware stopping investigation. Do not use raw elapsed-time partial batches as a posterior in play; this experiment does not correct compute-censoring bias.

## Reproduction

From repository root, use the frozen M403 selector inputs and the M477 runner. The runner and implementation hashes will be recorded in the M477 freeze before measured repetitions.
