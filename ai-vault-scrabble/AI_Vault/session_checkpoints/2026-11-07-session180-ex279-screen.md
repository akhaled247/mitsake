# Session 180 checkpoint: EX-279 screen and replay

## Mission state

NWL23-MACONDO-ELITE remains active; rung 13 remains blocked on frozen EX-182 significant-win promotion. No defaults changed and no champion promoted. EX-279 is closed at exploratory screen because the preregistered compute-match gate failed.

## Verified work

- Implemented opt-in `observed_play_softmax_posterior`: all-legal-move normalized static-equity softmax likelihood, fixed tau 3, 64 particles, public information only. Added native Rust probability calculation, Python fallback, SearchAgent selection, panel/replay CLI choices, and focused tests.
- Release build succeeded. Focused EX-279 plus existing posterior tests: 13 passed.
- M315 timing: 20/20 complete; median 931 ms, p90 2,887 ms, max 5,110 ms; passes the preregistered 6,000 ms update gate.
- Five-game EX-279 screen complete on both arms. Uniform +19.8, softmax +44.0; paired mean +24.2, approximate 95% CI [-78.6,+127.0]. Compute 4,841.9 versus 5,502.6 ms/search decision: treatment +13.65%, outside ±5%. No confirm or guardrail ran.
- Search elapsed time already includes posterior inference: `_choose_impl` backdates the rollout timer by the inference duration.
- Decision deadline overruns occurred in both arms (control 24/58, 30.85 s aggregate; treatment 27/55, 31.28 s aggregate). Treatment had 49 updates, six fallbacks, mean ESS 26.97, and 47.19 s summed inference time.
- Fresh timeline reruns completed all games (118 control turns, 119 treatment turns). Terminal spreads did not reproduce panel spreads. They are not panel confirmation data; preserve the discrepancy as replay variability/anomaly.

## Artifacts

- Preregistration: `experiments/EX-279_normalized_live_choice_posterior_preregistration.md`
- Results: `experiments/EX-279_normalized_live_choice_posterior_results.md`
- Timing JSON: `experiments/M-315_EX279_timing_20266169.json`
- Panel JSONs: `experiments/bench-external/EX-279_uniform_screen_20266189_5games.json`, `experiments/bench-external/EX-279_softmax_screen_20266189_5games.json`
- Replay traces: `experiments/traces/EX279_uniform_control_replay.jsonl`, `experiments/traces/EX279_softmax_treatment_replay.jsonl`

## Seed and continuation state

Screen seeds `20266189-20266193` consumed. Retire confirm seeds `20266194-20266213` and guardrail seeds `20266214-20266218`; do not recycle. Next fresh strength seed is `20266219` after registration. EX-182 remains promotion court.

## Compute-time semantics correction

`SearchAgent._choose_impl` starts a timer and subtracts `posterior.sampling_seconds` before measuring `rollout_elapsed_ms`. Thus the panel search elapsed time already includes posterior inference. The later EX280 report attempt to add inference again was double counting. EX279 remains +13.65% above control.

## Next concrete research action (M316)

Preregister an isolated runtime experiment, then implement a batched Rust API that evaluates normalized observed-action likelihoods for all 64 rack particles in one native call, reusing parsed board/cross masks and the trie. On the same 20 timing-gate states, compare exact probability/posterior parity with the current path and measure total update p50/p90/max. Do not change temperature, particle count, policy denominator, seed blocks, or production defaults. If batching materially reduces time, register a new matched-compute strength hypothesis on fresh seeds; if not, profile legal-move generation and reconsider approximation only as a separately preregistered algorithm.
