# EX-282 results: ESS-adaptive GADDAG posterior screen

**Disposition:** all arms complete; no confirm eligible. Treatment met compute match to uniform but missed the registered non-crushed spread gate. No champion/default change.

## Results

All three five-game arms completed all seeds `20266254-20266258`, no truncated games, no helper timeouts. Each used NWL23, Rust, Macondo simming, depth2, 12 candidates, 48 trials, 6,000ms decision deadline and 250ms reserve. Arms ran serially. The Macondo CGP reply RNG was not seeded per response, so shared initial game seed/seat schedule does not ensure common opponent trajectories.

| Arm | W-D-L | Mean spread (approx. 95% interval) | Score rate | Mean search ms/decision | Mean native search-call ms/decision | Cap-hit fraction | Deadline overruns | Wall time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Adaptive treatment | 1-0-4 | -43.4 [-107.3, 20.5] | .20 | 4,750.9 | 4,448.7 | .368 | 20 | 948 s |
| Fixed64 diagnostic | 3-0-2 | +1.0 [-88.9, 90.9] | .60 | 4,352.1 | 4,158.9 | .273 | 17 | 738 s |
| Uniform control | 1-0-4 | -73.4 [-147.7, 0.9] | .20 | 4,847.1 | 4,718.4 | .429 | 26 | 1,096 s |

Treatment posterior used 5,136 particles across 51 updates (mean 100.7/update), posterior ESS sum 2,004.5, six fallbacks (no previous action/no observed play). Total inference time was 15.36 seconds. Fixed64 used 3,584 particles across 56 updates and 10 fallbacks. Uniform used no posterior.

Per-seed search-seat spreads (adaptive/fixed64/uniform): `20266254 -36/+61/-54`; `20266255 -123/-57/-178`; `20266256 +51/+131/+55`; `20266257 -1/+4/-97`; `20266258 -108/-134/-93`. Descriptive paired deltas are adaptive-uniform +30.0 (approximate paired t 95% interval [-26.6,+86.6]) and adaptive-fixed64 -44.4 ([-109.5,+20.7]). Given five games and unseeded Macondo replies, these are noisy screen diagnostics, not confirmatory estimates.

## Frozen gates

- Completion/correctness: pass; all scheduled games completed in every arm, no truncations.
- Treatment compute vs uniform: pass; 4,750.9 vs 4,847.1 ms/decision, -1.98%, inside +/-5%. The panel timer already includes posterior inference.
- Non-crushed treatment: **fail**; mean spread -43.4 does not exceed -40, although score rate .20 exceeds .15.
- Confirmation: ineligible. No conditional confirm/guardrail seeds were reserved. No changes to EX-182 promotion or champion defaults.

The fixed64 diagnostic scored +1.0, but it used 9.16% less mean search time than adaptive and is not the primary uniform control. Adaptive did not demonstrate a competitive gain over fixed64 in this five-game screen. The treatment's +30 descriptive mean versus uniform is uncertain and cannot override the failed non-crushed gate.

Instrumentation correction: the reported `root_gen_seconds` encloses the entire native depth-2 search FFI call; it is not isolated root generation. The treatment broad native-call time was 4,448.7ms/decision, and the panel cannot identify the hot stage. M-334 directly measured legal root move-list enumeration at a 20.84ms trie median and failed the 20% GADDAG speed gate. M-333 passed only its model-matched mechanism screen; EX-282 does not establish stronger general play. Profile the full native call by stage next.

## Seeds and continuation

Consume and retire all screen seeds `20266254-20266258`; do not reuse. No confirm or guardrail block ran. Next fresh strength seed is `20266259`. Preserve panel artifacts:

- `bench-external/EX-282_adaptive_treatment_20266254_5games.json[ l ]`
- `bench-external/EX-282_fixed64_20266254_5games.json[ l ]`
- `bench-external/EX-282_uniform_control_20266254_5games.json[ l ]`

See [EX-282 preregistration](EX-282_adaptive_posterior_preregistration.md), [M-333 results](M-333_adaptive_ess_posterior_results.md), and session189 checkpoint. EX-182 remains frozen; rung13 remains blocked.
