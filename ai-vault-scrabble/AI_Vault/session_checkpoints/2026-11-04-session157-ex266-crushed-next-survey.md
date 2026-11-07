# Session 157 ? EX-266 crushed screen and next survey

Date: 2026-11-04

## Disposition

EX-266 Gumbel root policy treatment screen (seeds 20265566-20265570) averaged -62.4 spread (95% CI -165.24..+40.44), score rate .40 (2?3), so it met the preregistered crushed rule. The matched control screen (20265571-20265575) averaged -7.8 (-149.26..+133.66), score rate .60 (3?2). The approximate treatment-control difference was ?54.6 (95% interval ?229.5..+120.3). Treatment mean search time was 4,576.6ms, control 5,765.4ms; configured caps matched but realized compute differed. No confirms, guardrail, adoption, or rung promotion.

Same-seed replays verified Gumbel activation and disabled control diagnostics, but replay outcomes diverged from live outcomes and remain diagnostic. The treatment panel aggregator initially omitted root-rank counters; this was fixed and focused/full pytest passed, but the replay does not restore missing live-panel telemetry. Full pytest after the correction: 498 passed, 1 skipped. Release build and native tests passed. See [EX-266 results](../experiments/EX-266_gumbel_root_policy_results.md).

## Seed disposition

Screen blocks 20265566-20265575 are consumed. Conditional treatment/control confirm and guardrail blocks 20265576-20265620 were not run and remain reserved; do not reuse them. The seed ledger's sequential halving description was corrected: implementation used the existing uniform per-root allocation. Next fresh seed is 20265621.

## Next

M-285 surveys an untried mechanism, registers EX-267 blocks before preregistration/code, and applies the post-EX-239 exploration policy: integrated packages, up to 6,000ms per decision, 8 hours per hypothesis, 2 hours per five-game screen, and 4 hours for eligible paired 20-game exploration confirms. Keep project quality floors intact; only a fresh EX-182 significant-win confirm can clear rung 13.
