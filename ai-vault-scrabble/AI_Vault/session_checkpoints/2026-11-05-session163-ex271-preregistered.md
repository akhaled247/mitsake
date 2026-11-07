# Session 163 — EX-271 preregistered

## EX-270 closed

EX-270 treatment was crushed at −58.4 (95% CI −141.24..+24.44; score rate .20). Its timing/compute gate failed: 39/60 decisions exceeded 100ms late, p99 was 15,194.7ms, and mean search time was 7,441.9ms versus 2,895.1ms in control. All ten games were replayed. Conditional confirms `20265801-20265820` and guardrail `20265821-20265825` are retired unused. Rung 13 remains blocked and formal promotion stays frozen on EX-182.

## M-294 / EX-271 route

Surveyed Monte Carlo control variates in Veness, Lanctot, and Bowling (NeurIPS 2011), along with Scrabble score-differential context from Heuri and Quackle. EX-270 showed that uniform four-worker rollouts fit the deadline while exact candidate-board bingo enumeration did not.

EX-271 preregisters one intervention on the EX-270 uniform parallel court: adjust each candidate trial by the sampled opponent rack's tile-point sum minus its exact expected value under the unseen bag, using fixed coefficient −1. This is an unbiased zero-mean control variate and requires no additional move generation or samples. The falsifiable hypothesis is at least a 10% reduction in mean per-candidate rollout-mean variance plus improved matched-compute strength, without deadline failures.

Seeds were registered before preregistration/code: paired screens `20265826-20265830`; conditional paired confirms `20265831-20265850`; conditional hasty guardrail `20265851-20265855`. Next fresh seed after reservations: `20265856`.

## Next

M-295 is active. Run the full pre-change Rust pytest gate, then implement and test the estimator, telemetry, and panel/replay flag. Build release, verify all quality floors, run full pytest, and execute serial screens within the post-EX-239 policy. No commit.
