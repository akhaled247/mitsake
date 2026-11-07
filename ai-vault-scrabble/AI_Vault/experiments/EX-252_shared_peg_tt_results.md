# EX-252 results - shared PEG transposition table

**Disposition:** no promotion; stop EX-252 after the preregistered PEG activation/fidelity failure. Rung 13 remains blocked.

## Treatment exploration screen

- Seeds `20264896-20264900`, 5 complete games; valid panel JSON: [`EX-252_treatment_screen_20264896_5games.json`](bench-external/EX-252_treatment_screen_20264896_5games.json).
- Mean spread `-27.0` (95% CI `-138.5` to `+84.5`); score rate `.40` (95% CI `-.080` to `.880`); 2 wins, 3 losses.
- Total wall time 1,463.5 seconds. Mean search time 6,024.7 ms/decision; cap hit 40/58 decisions (`.6897`). The 6,000 ms exploration court was used; promotion remains frozen to EX-182.
- PEG diagnostic: 4 finalists, 26,864 nodes, 8,879 terminal leaves, 8,878 greedy leaves, 1 fallback, **0 physical worlds completed**, 405 TT probes, **0 TT hits**, **0 cross-world probes or hits**, max completed depth 2. Treatment did not meet the preregistered gate requiring completed worlds and cross-world reuse. No treatment confirm ran.
- Macondo helper memory reached about 4.47 GB during a long game. Treat this package as a resource hazard on this harness.

The point estimate is not crushed by the screen rule, but the treatment failed the mechanism activation/fidelity gate. The shared table had no completed world values to reuse. Do not promote or retune this mechanism from the screen.

## Matched-budget control attempt

- Reserved control seeds `20264856-20264860`; four completed game lines were `-23`, `-122`, `-49`, and `-166`. The fifth game timed out at the configured 1,200-second per-simulation Macondo limit. The runner produced no final JSON, so the control screen is **incomplete**; the four-game descriptive mean (`-90.0`) is not a panel estimate and has no inferential status. The entire seed block is consumed.
- No treatment/control comparison or confirm was run. The four control replay timelines are diagnostic only; their seed index is [`EX-252_control_partial_replay_seeds.json`](bench-external/EX-252_control_partial_replay_seeds.json), explicitly not a panel artifact.

## Replay forensics

Turn-level traces: [treatment, 5 games](traces/EX-252_treatment_replay.jsonl) and [control, 4 completed games](traces/EX-252_control_partial_replay.jsonl). Replay outcomes diverged from the live panel on several same seeds: treatment seeds `20264896` and `20264898`, and control seeds `20264856` and `20264858` changed sign. Macondo is time-budgeted in both seats; replay patterns below are qualitative and are not panel outcome evidence.

1. Opponent bingos appear early in multiple replays: `wINESOP` for treatment seed `20264897` (ply 6), `IROnWOOD` for treatment seed `20264900` (ply 3), `EPIGONI` for control seed `20264857` (ply 0), and `HONGIES` for control seed `20264859` (ply 0). The initial bingo-threat diagnosis remains plausible, but this experiment did not address it.
2. Opponent high-scoring replies recur in the midgame: `DUNGeON` and `EnTRIES` for treatment seed `20264896`; `BRITHS` and `GODETIA` for seed `20264897`; `ENSIFORM` and `QUANDARY` for seed `20264899`. These replays show repeated large reply swings, not evidence that the shared table reduced them.
3. Late scoring remains volatile: treatment seed `20264900` replayed a 140-point `QuIBBLE` at ply 21; control seed `20264859` replayed a 64-point `VIBRAtOR` late. Replays are too nondeterministic to attribute these losses to the treatment.
4. The trace replays do not recreate several live-screen outcomes. Keep them out of spread/score-rate calculations and use them only to locate candidate positions for a future targeted mechanism.

## Reproducibility and disposition

- Git HEAD: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; worktree dirty with EX-223/EX-252 and accumulated experiment work. The hash does not contain the worktree changes.
- Treatment CLI used Rust, `macondo-simming`, depth 2, 6,000 ms, 12 candidates, 64 trials, `equity_score_union`, iterative PEG TT and shared PEG TT, base seed `20264896`, 5 games. `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`.
- Control used the same command without PEG flags, base seed `20264856`. Four game lines completed; seed `20264860` timed out and no JSON was written. This consumed the control block.
- Focused correctness and Rust release tests passed before the screens; the full project pytest passed 467 tests with 1 skipped after the serializer fix. No tests ran concurrently with either panel.
- Conditional confirms `20264861-20264880` and guardrail `20264881-20264885` did not run; they remain unavailable for recycling. All treatment attempts `20264851-20264855`, `20264886-20264890`, `20264891-20264895`, and `20264896-20264900`, and control `20264856-20264860`, are consumed.
- Apply the owner-approved post-EX-239 exploration policy to the next preregistered hypothesis: integrated mechanisms and exploration compute may vary within its caps. The EX-182 significant-win promotion criterion and quality floors are unchanged.
