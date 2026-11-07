# Session 160 — EX-269 timing pass, treatment crushed

## Outcome

EX-269 completed its preregistered treatment and no-reserve control screens. The 250ms reserve treatment passed the deadline gate but was crushed on strength: mean −73.4, 95% CI [−96.41, −50.39], score rate 0.00, 0–5. The cooperative no-reserve control was +43.6, 95% CI [−44.83, +132.03], score rate 0.60, 3–2. The treatment-control screen difference is approximately −117.0 (independent-normal 95% CI [−208.3, −25.7]); because the blocks are different and only five games each, this is diagnostic, not a paired strength result.

Treatment timing from 52 live decisions: p50/p90/p99/max 5,806.9/5,859.6/6,089.8/6,089.8ms; 0/52 were over 100ms late, so the preregistered deadline gate passed. Control timing from 61 decisions: 6,056.1/6,091.3/6,116.3/6,116.3ms; 3/61 were over 100ms late. Treatment and control average search times were 5,177.9 and 5,172.3ms/decision, with 40/52 and 46/61 cap hits respectively. The screen does not establish a causal strength effect from the 250ms reserve.

All ten live games were replayed with the cooperative flag mirrored and the treatment reserve set correctly. Treatment replays: 110 turns, 105 common live/replay keys, 16/52 exact search-move matches, spread MAE 37.85. Control replays: 121 turns, 116 common keys, 22/57 exact matches, MAE 33.79. Replays are diagnostic because of wall-clock divergence. Treatment losses all included opposing high-scoring plays; examples include `CONATUs` 124, `HISTORI` 140, `NEOLITH` 94, and `NCHANTS` 101.

## Gate and routing

- No confirms, guardrail, adoption, or rung promotion. Rung 13 remains blocked; EX-182 remains the only formal promotion court.
- Retire EX-269 conditional confirm blocks `20265746–20265785` and guardrail `20265786–20265790` unused. Screen blocks `20265736–20265745` are consumed. Next fresh seed is `20265791`.
- Proceed to M-292: survey the next distinct mechanism from the wider research ladder, then preregister a coherent integrated EX-270 package under the post-EX-239 tools and caps. Do not retune EX-269 reserve or revisit EX-223 parameters.

## Artifacts

- Results: [`EX-269_soft_hard_deadline_reserve_results.md`](../experiments/EX-269_soft_hard_deadline_reserve_results.md)
- Preregistration: [`EX-269_soft_hard_deadline_reserve_preregistration.md`](../experiments/EX-269_soft_hard_deadline_reserve_preregistration.md)
- Panel JSONs: `bench-external/EX-269_treatment-screen_20265736_5games.json`, `bench-external/EX-269_control-screen_20265741_5games.json`
- Live and replay traces: see the results memo.
- Panel HEAD was `24f491e`; worktree was dirty and no commit was made.
