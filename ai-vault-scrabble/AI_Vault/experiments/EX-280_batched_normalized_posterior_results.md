---
title: EX-280 batched normalized posterior screen results
agent_load: optional
---

# EX-280: batched normalized live-choice posterior

**Disposition:** The five-game screen completed but failed the preregistered compute-match gate. No confirm, hasty guardrail, or champion change.

## Frozen paired screen

Both arms completed all five registered games on seeds `20266219-20266223`, with no truncated games. The treatment used the opt-in tau=3, 64-particle normalized posterior through M316's batched native implementation; control used uniform opponent racks. Both used the frozen EX280 6,000ms end-to-end court.

| Arm | Mean spread | W-D-L | Score rate | Search ms/decision (includes inference) | Inference diagnostic ms/decision |
|---|---:|---:|---:|---:|---:|
| Uniform control | -25.8 | 1-0-4 | 0.20 | 4,233.9 | 0 |
| Batched posterior | -8.2 | 3-0-2 | 0.60 | 4,652.9 | 237.1 |

Paired treatment-minus-control spreads were `[+148, -96, -23, +75, -16]`, mean **+17.6**, approximate paired t 95% interval **[-100.2, +135.4]**. This is inconclusive and not strength evidence. The treatment was not crushed by the preregistered screen criteria, but search compute was **9.90% higher** than control, failing the +/-5% gate. Therefore the registered 20-game confirm and hasty guardrail were not eligible; retire seeds `20266224-20266243` and `20266244-20266248`. Screen seeds are consumed; next fresh strength seed remains `20266249`.

### Compute accounting audit

The panel's `mean_search_ms_per_decision` is the compute metric. `SearchAgent._choose_impl` backdates its timer by `posterior.sampling_seconds`, so `rollout_elapsed_ms` already includes posterior inference. Adding `posterior_sampling_seconds_total` double counts it. EX280 compute is 4,652.9 vs 4,233.9 ms/decision, or **9.90%** higher. EX279 is 5,502.6 vs 4,841.9, or **13.65%** higher. Both remain outside +/-5%; no confirm was eligible.

Treatment had 54 posterior updates, nine fallbacks (five opening/no prior, three own pass/non-play, one no observed opponent play), summed inference time 14.94 seconds, summed ESS 1,494.73 (mean 27.68/update), and 22/63 depth-2 cap hits. Treatment logged 22 deadline overruns (39.39 seconds aggregate); control logged 19 (23.35 seconds). The posterior update itself is much faster after batching, but actual decision compute remains unmatched.

## Replay and reproducibility

Fresh five-game replays completed: 124 control turns and 119 treatment turns. None of the five control terminal spreads matched its original panel; one of five treatment terminal spreads matched. See [control trace](experiments/traces/EX280_uniform_control_replay.jsonl) and [treatment trace](experiments/traces/EX280_softmax_treatment_replay.jsonl). The replay script starts a fresh Macondo CGP helper on each opponent turn, and `macondo_bot_play` passes no explicit opponent RNG seed. Thus repeated Mitsake seeds and seat schedules do not reproduce opponent choices. Treat the replays as separate diagnostic games, not as validation or additional strength evidence. Future paired reports must disclose this limit; exact common-random-number pairing against Macondo is not established.

Panel artifacts: [uniform control](experiments/bench-external/EX-280_uniform_screen_20266219_5games.json) and [batched posterior treatment](experiments/bench-external/EX-280_softmax_screen_20266219_5games.json). The five-game panel fit the two-hour arm caps; all games completed. No defaults changed.

## Next research direction

M316 passed its isolated exact-output and median-speedup gate, but EX280 still exceeded the total-compute band. Do not repeat EX280 unchanged, tune on these five seeds, or run the conditional confirm. The next experiment should isolate complete decision cost and overrun behavior by game phase, separating posterior inference, root generation, and rollout time. Before another strength screen, preregister either a fixed-work matched-compute protocol or a decision allocator that explicitly charges inference against rollout budget, and test it on held-out fresh seeds. Keep the normalized model opt-in until a matched-compute strength result exists.
