# M715 disposition: result serialization failure

**Date:** 2026-11-17. **Primary family:** Data, opponent characterization, or empirical behavioral models. **Status:** unadjudicated; stopped at the registered hard failure.

## Outcome

The target-root cohort collection succeeded: 20 public SearchAgent roots from 23 source games were frozen. The first scoring root completed its registered 1,536 native calls, but the runner then failed while constructing the result row: it expected `search_seat` on the root record, although that field was stored only in the parallel source-game manifest. The run produced no durable per-root results or analysis.

The treatment and control decisions and finite-reference values were computed ephemerally for the first root inside the failed process, then lost when result construction raised `KeyError`. Those transient values were not read, summarized, persisted, or used to make a selection or tuning decision. Under the preregistered fail-closed rule, stop M715; no retry, root replacement, or remaining evaluation is authorized by this registration. The frozen model-transfer hypothesis remains unadjudicated. This is an implementation/protocol failure, not evidence for or against the model.

## Integrity and eligibility history

- The original pre-seed Tier1 attempt did not check the preregistered eligible legal-action range. That attempt and the subsequent search for a root in the original 12-40 range are preserved. No reserved M715 seeds were used in those probes.
- A pre-seed amendment widened only the eligible legal-play count to 12-300 after 20 seed-free fixtures found no root in the original range; this explicitly makes legal-count distribution shift part of the target-domain question. All other root criteria and every outcome threshold stayed fixed.
- Corrected Tier1 passed on a seed-free SearchAgent-vs-Greedy root at ply 8 with 173 legal plays. Champion SearchAgent selected a legal action in 0.0855 seconds; Python/Rust top-12 parity and finite frozen-model predictions passed. Focused M714 feature/model tests passed 2/2 and Python compilation passed.
- Implementation/native/model freeze SHA-256: `1143be51aa4d4533b6ee110f6d50a895c1382bbc523816c87d6e408c6c48ce41`.
- Frozen cohort SHA-256: `2c4dfacd625c811683ca689ea030bc03d34c828d79e51107d0f95b1daa2a0a6c`.
- Exact failure and seed disposition are in `M-715_protocol_failure.json`. No result JSON, analysis, competitive-strength result, default, champion, or EX-182 change was produced.

## Seed disposition

Retire source-game seeds **7150201-7150223** as used to generate the frozen cohort; retire **7150224-7150500** unused. The first target root was the only position whose value calls were attempted, and its ephemeral world streams are retired with the source seed. All M715 root rows are sealed to this failed registration and may not be reused. No replacements or continuation under M715. No Macondo seed was consumed; the next fresh Macondo seed remains **20296628**.

## Continuation

Do not reuse the frozen M715 roots, source seeds, ephemeral values, or selection comparisons. Any later test of this transfer question requires a new ID, a new preregistration, fresh source games and reference streams, and a pre-run schema test that exercises the complete result serialization path. The next hypothesis is selected by the documented three-family slate; M715 did not test its transfer claim.
