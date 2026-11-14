# M477 results: deadline-truncated posterior prefixes

**Disposition: preregistered hypothesis falsified.** A 500ms truncated batch in the known high-cost state completed only 3–4 of 64 rack likelihoods. On all five measured repetitions, weighting those proposals was no closer to the full-64 posterior than leaving the proposal prefix unweighted. Do not reuse truncated partials as a posterior or repeat this raw-prefix salvage idea unchanged.

## Frozen design and integrity

The runner selected the five M403 development states from the frozen M402-control trace and M310 audit. Both SHA-256 checksums matched the preregistration and implementation freeze. One warmup pair per state was excluded; five measured RNG-seeded pairs per state used the same proposal seed and fixed 64-proposal budget. The fixed high-cost state was state 3, as identified before M477. Runtime was 71.56s. The frozen source checksums all matched after the run.

The diagnostic-only API leaves timeout results `updated=false`, `particles=()`, and `fallback_reason="inference_budget_exhausted"`. The four existing production callers do not request or read diagnostic fields. Focused test coverage confirms the default remains empty and the opt-in fields cannot make a partial posterior valid.

## Results

| Frozen state | Completed likelihoods per measured call | Median budgeted call (ms) | Mean weighted-prefix TVD to full-64 | Mean unweighted-prefix TVD | Weighted closer |
|---:|---|---:|---:|---:|---:|
| 0 | 64, 64, 64, 64, 64 | 228.21 | 0.0000 | 0.0000 | 0/5 |
| 1 | 64, 64, 64, 64, 64 | 198.33 | 0.0000 | 0.4222 | 5/5 |
| 2 | 64, 64, 64, 64, 64 | 142.54 | 0.0000 | 0.4824 | 5/5 |
| 3 (high-cost) | 4, 4, 4, 3, 3 | 601.91 | 0.9437 | 0.9437 | 0/5 |
| 4 | 64, 64, 64, 64, 64 | 107.00 | 0.0000 | 0.0000 | 0/5 |

The high-cost state’s weighted and unweighted prefix distances were exactly equal on all five measured streams. Its weighted-prefix TVD ranged from 0.9375 to 0.9531. The timeout cap is a native-work budget; measured end-to-end inference time can exceed 500ms due to setup and dispatch overhead, consistent with the registered 500ms inference configuration.

## Interpretation

M477 falsifies the proposed salvage mechanism in its target regime: a 3–4 rack prefix did not recover useful posterior information over the proposal distribution. The weighted estimator was informative in ordinary states 1 and 2 when all 64 likelihoods completed, but that does not support accepting a truncated high-cost batch. The positive outcome in those complete states also identifies a better next question: when does posterior information change root action values enough to justify its compute?

This is a development-state distribution diagnostic, not strength evidence and not a correction for compute censoring. Total-variation closeness to the full-64 approximation is not a test of root-decision regret. No production default, champion, or EX-182 court changed.

## Reproduction and artifacts

From repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m477_deadline_partial_posterior_diagnostic.py `
  --output .\ai-vault-scrabble\AI_Vault\experiments\M-477_partial_prefix_diagnostic.json
```

Artifacts: [preregistration](M-477_deadline_partial_posterior_diagnostic_preregistration.md), [implementation freeze](M-477_implementation_freeze.json), and [raw paired diagnostic data](M-477_partial_prefix_diagnostic.json). Raw JSON SHA-256: `77d47994eb7b1e47f929b3bcc0a09d6a5f123988347a6f91ab2f0508bee1591e`.

## Next experiment

M478 should measure the posterior’s **decision value**, not the accuracy of its rack distribution in isolation. On a new registered public-state cohort, compare root-action value estimates under uniform racks, the full posterior, and a compute-matched treatment using common rollout randomness; measure held-out best-action regret against a larger-budget reference and stratify by state/position. Freeze candidate set, compute, proposal streams, and regret statistic before evaluation. Use the M403/M477 states only to develop instrumentation; do not tune or confirm on them. Do not allow deadline-partial posteriors into play.

External mechanism context: [Agarwal, Vats & Elvira (2021)](https://arxiv.org/abs/2108.13289) motivates assessing uncertainty in the quantity actually used for decisions, while [Murray, Singh & Lee (2021)](https://doi.org/10.1017/dce.2021.6) describes length bias under state-dependent computation. M477 supports neither paper’s guarantees in this setting; it tested only whether a small raw prefix matched one fixed 64-sample posterior more closely.
