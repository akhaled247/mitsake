# M-338 results: setup versus post-reply trial work

**Disposition:** The run completed and showed stable timing boundaries, but the preregistered overhead gate failed. Do not treat the apparent phase shares as a validated cost attribution or use them to select an optimization.

## Results

- 20/20 states completed, no cap hits, same actions/work as M-336 on all 20.
- The M338 profile path's median full-call time was **18.6% above M-336**, exceeding the 10% overhead ceiling.
- Stage timers were finite and consistent: setup + reply + post-reply remainder fit inside the total trial-body time.
- Raw medians: setup was **0.10%** of non-reply trial-body time; post-reply remainder was **99.90%**. The post-reply remainder includes board/mask changes, our response generation, rack draws, and score/leave updates, so it is still too broad to identify a concrete hot operation.

The registered H338 phase-share threshold appears in raw data (post-reply >=60% in 20/20), but the preregistered quality gate requires <=10% overhead. Because that gate failed, the phase-share claim is **invalidated for decision-making**. Preserve the result as an overhead-contaminated measurement.

## Follow-up

M-339 will compare profiling disabled/enabled in the same process, interleaved on the same states and fixed work. This will distinguish instrumentation cost from cross-run timing variance. Keep opt-in profiling off by default and make no search changes.

## Artifacts

- [M-338 preregistration](M-338_trial_remainder_preregistration.md)
- Raw data: `M-338_trial_remainder_profiling.json`
- Shared harness: `mitsake/scripts/m335_native_stage_timing.py`
- M-336 baseline and M-337 prior profile results in adjacent memos.
