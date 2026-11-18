# M642 result: action-likelihood transfer to rack posterior

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, hidden-information modeling (streak 1). **Status:** integrity passed; predictive hypothesis inconclusive; registered predictive gate failed. **No strength, strategy, EX-182, default, champion, or promotion inference.**

## Registered claim and outcome

M642 tested whether M641's fixed `gamma=1.25` action likelihood improves hidden-rack composition prediction over the existing `gamma=1.0` equity likelihood. The frozen sample was 80 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` games (seeds 20271143–20271222), capped at 16 plies. The unchanged public selector retained the first eligible state from 78 distinct games; the two other games had no eligible state. Predictions used 64 particles, temperature 6, paired proposal RNG seeds, full-support likelihoods, and a 500 ms deadline per arm.

Integrity passed for all 80 games and all 1,280 turn rows. Public transitions, legal plays, rack-label replay, prediction hashes, source freeze, and the no-search-rack-leak checks passed. Predictions were frozen before the scorer read actual rack labels.

| Measure | Result | Registered gate |
| --- | ---: | --- |
| Treatment minus control normalized rack Brier | −0.00000393 | — |
| 95% game-cluster bootstrap CI, 20,000 resamples | [−0.0000492, +0.0000272] | Upper endpoint must be < −0.00001 |
| Control posterior update fraction | 68/78 = 87.18% | ≥75% |
| Treatment posterior update fraction | 66/78 = 84.62% | ≥75% |
| Treatment minus uniform mean Brier | +0.00012394 | ≤+0.00010 |

The primary interval crosses both zero and the registered meaningful-gain boundary, so it is inconclusive under the preregistered rules; it does not meet the separate criterion for evidence against a gain. The treatment-vs-uniform safeguard fails. The predictive gate therefore fails, and the mechanism is not promoted or integrated into engine decisions.

## Runtime and diagnosis

Observed full-call wall times were within 500 ms for 67/78 control calls (85.9%) and 62/78 treatment calls (79.5%). Median times were 271.9 ms and 286.8 ms; p95 times were 540.5 ms and 542.2 ms; maxima were 1,670.9 ms and 637.3 ms. The two update-fraction gates passed, but several calls crossed the requested cap. Runtime overruns are retained as a limitation, not hidden by the `updated` flag. The synthetic feasibility check had passed its minimum 75% threshold, with the first control call counted as a miss.

M641's action-likelihood gain on the actual played rack did not clearly transfer to a posterior over hypothetical racks. The point estimate is close to zero, uncertainty is wide, and treatment was slightly worse than uniform under the registered guardrail. This is consistent with a transfer failure, particle/budget limitations, or insufficient precision; this cohort does not distinguish those explanations. Do not retune gamma or particle settings on M642 labels, and do not repeat the same treatment unchanged on these seeds.

## Prelabel manifest correction

After collection, the frozen collector's complete manifest was found to omit the derived `freeze_sha256` field expected by the predictor. The predictor stopped before public replay and posterior calls. The original manifest and all collection artifacts were retained unchanged. Before selection or label scoring, a documented metadata-only correction validated the original panel/turn hashes and seed coverage, derived the missing source-freeze hash, and wrote a separate manifest sidecar. It reused the frozen public replay/prediction functions and the frozen scorer; it did not change the cohort, selectors, policies, metric, or gates. The correction note and wrapper hashes are in the result JSON.

## Artifact integrity

| Artifact | SHA-256 |
| --- | --- |
| Implementation freeze | `b6627e6c972fed5846048034213847aa673ff6de4c152cf8f473c29e2f082b44` |
| Original collection manifest | `16766baaffbda48eeead13f64ae9d75cdd2d5965a327385578cac827dff42527` |
| Corrected manifest sidecar | `c13bc7df51d4e6ac24824267e50b2f4c3d418a8b0c2b3d90901c5306e5a3c139` |
| Collection panel | `745de8e27f3cb6b8df1fbeb9a8997df091758fa107cdc62efdc5e2d6fe94f432` |
| Turn stream | `012030c87e0fb66cda1685cdf9f0a913632c37cdc73df4581e0a6403022a22ee` |
| Collection log | `4640f71f4dcc31a65d0c8a1616cc8e45c0f2f71ab2d3afa5d00f3faba3743a9a` |
| Label-blind predictions | `367355afee636a60cc48ff794dec045d62626ad1bb2dab9b70cd673d0f25a866` |
| Prediction freeze | `594d13566e49e73dfc7ab8ad0a24bb831f2405a4a04b87f04470fe5363b8b4e3` |
| Scored results JSON | `d0a62438c971d6cf8ca6b9eabd7bd50d8281c1653d2f822a6b91455f8440c98d` |
| Prelabel correction note | `7579b46ec55cd853223b05ee548145a9ec9756fe1c362292fc0ba6a7a460628b` |

Correction runner SHA-256: `d14201475566909aa8f6fbce87da03a7d8c56947c3913848aa3b4073084ec23c`. Scoring wrapper SHA-256: `3b73fef6ee7043295b84e4fd5c9c17f6b4d1843590e0df9abd7569638de5d8d8`.

## Reproduction and next step

Build and focused correctness command are recorded in `M-642_tier1_correctness_runtime_results.md`. Collection, prelabel correction, and scoring commands are in the correction note. Preserve the seed block as spent and retired; next unreserved Macondo seed is 20271223. Select the next substantive hypothesis from a three-family slate, and do not use M642 rack labels to tune this mechanism.
