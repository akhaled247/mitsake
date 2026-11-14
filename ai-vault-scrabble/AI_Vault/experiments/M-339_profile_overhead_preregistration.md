# M-339 preregistration: interleaved profiling overhead

## Question

Did M-338's 18.6% apparent overhead come from trial-timer instrumentation or cross-run timing drift? Compare the same release binary with all stage timing disabled versus opt-in enabled in an interleaved paired design.

## Hypothesis

H339a: enabling the diagnostic stage timers increases paired median full-call elapsed time by no more than 10%, while preserving exact action and work parity on the same inputs.

## Method

Use the 20 M-335 local states, 12 candidates, `trials=8` per candidate, cap 60,000ms. For each state, create identical agents/RNG seeds, one with `diagnostic_depth2_stage_timing=False` and one with it true. Warm each once, then perform two measured paired comparisons; alternate on/off order by state and pair. Reset RNG identically before each call. Record total call time, action, cap status, aggregate completed trials, and timer values. The binary and process remain constant throughout.

## Gates

Pass if all 20 states complete, no call hits the cap, on/off actions and work counts match for every paired call, and the median paired runtime delta is <=10%. Falsify if parity fails or paired median overhead exceeds 10%. Incomplete if the five-minute wall cap is reached before all states; do not relax any threshold.

This isolates total diagnostic-timer overhead; it does not validate M-338 phase shares or retroactively pass M-338. No strength data or seed ledger entries are involved.

Registered 2026-11-07 before M-339 implementation/results.
