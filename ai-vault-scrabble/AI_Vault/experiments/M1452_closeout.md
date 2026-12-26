# M1452 closeout: smoke gates failed, no strength inference

The one-root depth2 paired screen did not launch. Smoke seed 20303690 hit the pre-continuation 2,050 ms root guard; per-arm latency was not retained, and no terminal outcomes were generated. A separately reserved clock-attribution diagnostic, seed 20303703, then stopped before treatment at ply 0 because independently instantiated identical depth1 controls selected different actions. No game result or move-quality comparison was read.

The shared-prefix implementation therefore fails its integrity preflight. M1452 main seeds 20303691–20303702 were retired without invocation. No strength, clock-feasibility, or policy-value conclusion is supported. The next implementation should make one D1 decision on the common public prefix and replay it into both games, then branch agent state at the treatment root; it requires a new preregistration and fresh seeds.

Evidence: `M1452_initial_smoke_clock_failure.json`, `M1452_smoke.json`, `M1452_protocol_amendment_01.md`, `M1452_protocol_amendment_02.md`, and the seed registry.
