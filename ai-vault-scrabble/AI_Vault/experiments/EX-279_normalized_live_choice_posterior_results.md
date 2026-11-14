---
title: EX-279 normalized live-choice posterior screen results
agent_load: optional
---

# EX-279: normalized live-choice posterior

**Disposition:** Screen complete; no confirm or guardrail eligible because measured search compute missed the preregistered ±5% match. No champion change. The frozen M314 reply-likelihood result motivated this strength test but did not predict its outcome.

## Gates and implementation

- Release native extension built with `maturin develop --release` from `mitsake/` using `ai-vault-scrabble/.venv`.
- Focused EX-279 and existing observed-play posterior tests passed: 13 tests. Native likelihood matched an independent Python all-legal-move softmax, including a blank and repeated rack letters and an action outside the ordinary top-12; valid posterior update, invalid-transition fallback, unavailable action, and invalid temperature were checked.
- The frozen timing gate completed all 20 first-eligible M314 replies: median update 931 ms, p90 2,887 ms, maximum 5,110 ms (6,000 ms limit). Result: [timing JSON](experiments/M-315_EX279_timing_20266169.json).

## Paired five-game screen

Both arms used seeds `20266189-20266193`, Macondo `macondo-simming`, and the preregistered six-second court. All games completed without truncation.

| Arm | Mean spread | W-D-L | Score rate | Mean search ms/decision (includes inference) |
|---|---:|---:|---:|---:|
| Uniform rack control | +19.8 | 3-0-2 | 0.60 | 4,841.9 |
| Softmax posterior | +44.0 | 2-1-2 | 0.50 | 5,502.6 |

Paired treatment-minus-control spreads by seed were `[+133, +146, -136, 0, -22]`, mean **+24.2**, approximate paired t 95% interval **[-78.6, +127.0]**. This is inconclusive exploratory evidence, not a demonstrated strength gain. The timer backdates its start by the measured posterior inference duration, so `mean_search_ms_per_decision` already includes posterior work; adding separately logged inference would double count it. Treatment compute was **5,502.6 ms/decision** versus **4,841.9 ms** control, or **13.65% higher**. This fails the frozen +/-5% criterion. Both arms also recorded deadline overruns: control 24/58 decisions (30.85 s aggregate), treatment 27/55 (31.28 s aggregate); this is retained as a harness/clock concern, not used to alter the frozen comparison.

Treatment diagnostics: 49 posterior updates from 55 search decisions; six fallbacks (five opening/no-previous-action, one no observed opponent play); 3,136 particle proposals; summed ESS 1,321.32 (mean 26.97/update); summed inference time 47.19 s. There was one exact endgame solve. The posterior works, but inference consumes enough compute to make this fixed 48-trial package unmatched.

## Replays and reproducibility note

The timeline harness completed five fresh replays per arm: 118 control turns and 119 treatment turns. See [control replay](experiments/traces/EX279_uniform_control_replay.jsonl) and [treatment replay](experiments/traces/EX279_softmax_treatment_replay.jsonl). Replayed terminal spreads did not equal the original panel spreads on any seed. These are fresh reruns, not saved move logs; the mismatch is recorded as replay variability and is not a validation of the original panel outcomes. Do not treat replay outcomes as additional strength data.

Panel artifacts: [uniform control](experiments/bench-external/EX-279_uniform_screen_20266189_5games.json), [softmax treatment](experiments/bench-external/EX-279_softmax_screen_20266189_5games.json). Timing/correctness implementation and commands are recorded in the M315 checkpoint. Screen seeds are consumed. Retire unused conditional confirm seeds `20266194-20266213` and hasty guardrail seeds `20266214-20266218`; next fresh seed remains `20266219`.

## Interpretation and next experiment

The current weakness is no longer an uncalibrated likelihood: held-out live choices preferred normalized `tau=3`, and M316 batching cut median isolated update time. Yet complete timed decision remained 13.65% above control. Do not repeat this screen unchanged or reduce the fixed trial count post hoc. M316 tested the native batching hypothesis; future work must account for the entire search decision, including inference and deadline overruns, before another strength panel.
