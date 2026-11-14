# M-336 results: fixed-work action reproducibility

**Disposition:** All 20 states selected the same action across two measured repeated calls with reset RNG and no cap hit. This supports the interpretation that M-335's two mismatches arose from cap truncation. The preregistered fixed-work gate itself was not met because the `trials=8` parameter controls trials per candidate, while the diagnostic counter totals all candidate-trial evaluations; the registered expectation of exactly eight total was incorrect. This is a measurement-definition failure, not a strength result.

## Method and result

Used the same 20 M-335 local states, 12 candidates, configured `trials=8`, nominal cap 60,000ms, one warmup, and two identical-RNG measured calls per state. All 20 positions completed both calls with `cap_hit=false`. Within each state, both repeated calls had exactly the same aggregate completed trial count (range 104-192 across states), and chosen action was identical in all 20/20. The per-call aggregate varies by state because the candidate pool returned by `equity_score_union` varies; it was stable within each state.

The run completed in 123.0 seconds. M-335's two unstable states had cap-limited count differences; M-336's uncapped repeated calls were stable. This supports, but does not prove, time-based truncation as the cause. No hidden state or policy mechanism was isolated beyond these observations.

## Gate disposition and follow-up

The preregistration required exactly eight total completed trials, which was not the meaning of the public `trials` parameter. Preserve this as a preregistration/metric-definition failure; do not retroactively relabel the gate as passed. The follow-up observation—same per-state work count, no cap hit, and exact action agreement—is a useful mechanism result. Next instrument residual search at the individual trial level and record candidate count, completed candidate-trial pairs, rack draw, reply generation, evaluation, and aggregation time. No strength seeds were used; champion and EX-182 remain unchanged.

## Artifacts

- Preregistration: [M-336](M-336_fixed_work_reproducibility_preregistration.md)
- JSON: `M-336_fixed_work_reproducibility.json`
- Source states: `traces/M-335_local_softmax_states_333040.jsonl`
- Shared diagnostic harness: `mitsake/scripts/m335_native_stage_timing.py`
