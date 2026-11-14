# M604 results: hidden-rack predictive reply likelihood pilot

**Disposition:** inconclusive development pilot. No strength, independent-confirmation, promotion, or default inference.

## Integrity and frozen predictions

M604 reused the M569 cohort (seeds 20269898–20269937) solely as a development pilot. The 40 games passed full replay integrity. The immutable M569 replay/posterior modules and the turn stream matched their respective M569 implementation and analysis freezes after documenting later M602/M603 changes in the provenance amendment.

The predictor froze **40** next-action states and rack ensembles before target action labels were scored. The pre-scoring freeze covers the prediction rows, code, preregistration/amendments, cohort, replay modules, and posterior implementation. Scoring then used the native exact all-legal T4 softmax probability for each rack particle. Thirty-eight target actions were plays and met the minimum game count; two selected states were exchanges and were excluded from the conditional-on-playing metric as preregistered.

Artifacts: `M-604_prediction_rows.jsonl`, `M-604_prediction_freeze.json`, `M-604_scoring_freeze.json`, `M-604_results.json`, preregistration, and provenance amendment. No strength panel was run.

## Registered result

Posterior-mixture minus uniform-mixture target action log likelihood averaged **−1.136 nats/play** over 38 game clusters. The game-cluster bootstrap 95% interval was **[−108.096, +90.517]**. This spans both directions and does not establish a benefit or harm.

The dominant limitation was support coverage: only **42.1%** of target actions had nonzero probability under the 64-particle posterior mixture, and the uniform 64-rack mixture also covered **42.1%**. The posterior updated in 86.8% of states, with mean ESS 21.54 and mean inference time 345.8ms. The preregistered positive gate required posterior support >=70% as well as a lower interval endpoint >+0.05; neither passed. The negative gate (upper endpoint <=0) also failed. The pilot is therefore **inconclusive**, not evidence against history-conditioned rack inference.

Zero-probability events produce a very wide log-likelihood interval. The result primarily shows that 64 sampled racks per state do not cover enough observed actions for this predictive test. The identical posterior/uniform support rate suggests the chosen particle budget and action feasibility dominate the measured comparison. Do not tune this reused cohort or treat its point estimate as a strength claim.

## Reproduction

From `mitsake/`:

```powershell
& .\.venv\Scripts\python.exe scripts/m604_hidden_rack_predictive_likelihood.py --predict
& .\.venv\Scripts\python.exe scripts/m604_hidden_rack_predictive_likelihood.py --score
```

The first command performs full game replay, forms rack predictions without target action labels, and hashes the prediction rows. The second verifies `M-604_scoring_freeze.json` before reading labels. The predictive likelihood uses the native streaming all-legal softmax routine. An initial Python scoring implementation was interrupted for runtime before it emitted a result; no partial outcomes were inspected. The frozen native scorer then completed.

## Next experiment

Investigate support-aware rack sampling as a separate algorithm question. On fixed hypothetical states, compare 64-particle uniform and history-conditioned proposals with larger or stratified proposals; report target-action coverage, effective sample size, inference cost, and posterior predictive calibration on a fresh held-out cohort only after the mechanism study. Do not repeat M604 unchanged or use its reused cohort for temperature/shrinkage tuning.
