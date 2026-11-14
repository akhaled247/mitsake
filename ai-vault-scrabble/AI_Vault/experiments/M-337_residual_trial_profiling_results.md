# M-337 results: residual trial-phase profiling

**Disposition:** Measurement quality gates passed. Reply generation was a substantial but inconsistent share of trial time (median 50.5%); neither the registered support nor falsification threshold was met. No bottleneck family is selected yet, and no search behavior/default changed.

## Method

Opt-in Rust instrumentation measured the total body time of `depth2_trial_value` and the nested opponent reply-selection/generation interval. Root movegen and candidate ranking timers remain available under the same opt-in flag. The flag defaults off. The measured reply interval includes the existing reply generator or counter-search reply routine, but excludes subsequent board application and score updates.

Used the 20 NWL23 local states from M-335, 12 candidates, `trials=8` per candidate, 60,000ms cap, one warmup, and two identical-RNG measurements. All states completed without cap hits; per-state aggregate trial counts matched across repeats. Compared action identities and per-state timing with M-336. Wall time was 123.8s.

## Results

- 20/20 states completed; no errors or cap hits; repeated actions matched all states.
- M-337 actions matched M-336 on all 20 states.
- Median full-call timing increase versus M-336: **0.19%**, below the registered 10% overhead ceiling.
- Timers were finite/nonnegative, and reply-generation time did not exceed trial-body time beyond the registered tolerance.
- Median reply-generation share of trial-body time: **50.48%**.
- At least 60% share: **4/20 states** (registered support required 16/20).
- Below 30% share: **4/20 states** (registered falsification required 10/20).

The result is mixed/inconclusive. Reply generation matters, but it is not consistently dominant enough to justify optimizing it alone. The remaining trial body includes rack/bag setup, board/mask transitions, and score/value aggregation; the present diagnostic does not distinguish those pieces.

## Next

Add non-overlapping timers for sampled-rack/bag setup, board/mask transition and scoring, and aggregation around each completed candidate-trial pair. Keep profiling opt-in and compare full-call overhead against the M-336 baseline. Use the same fixed-work data, then select the dominant phase or preserve a mixed-workload profile if no phase dominates. No competitive seeds were used; next fresh strength seed remains `20266259`; champion and EX-182 remain unchanged.

## Artifacts

- Preregistration: [M-337](M-337_residual_trial_profiling_preregistration.md)
- Raw per-state/repeat data: `M-337_residual_trial_profiling.json`
- Shared harness: `mitsake/scripts/m335_native_stage_timing.py`
- Rust instrumentation: `mitsake/scrabble_native/src/search.rs`; opt-in bridge: `mitsake/scrabble_native/src/lib.rs`, `mitsake/scrabble_engine/native_bridge.py`
- M-336 baseline/result: [M-336 results](M-336_fixed_work_reproducibility_results.md)
