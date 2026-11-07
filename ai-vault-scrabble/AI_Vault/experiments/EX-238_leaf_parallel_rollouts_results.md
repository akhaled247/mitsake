# EX-238 results: four-worker independent rollout batches

## Disposition

**Ambiguous; rung 13 remains uncleared and the mechanism is not promoted as a strength change.** The 20-game confirm mean was **−23.45 points** (95% CI **[−70.93, +24.03]**), with score rate **0.25** (5–15). The positive five-game screen did not predict the confirm and is not a rung result.

The screen mean was **+30.6** (95% CI **[−33.34, +94.54]**), score rate **0.40** (2–3), so the registered confirm proceeded. The five-game `macondo-hasty-cgp` guardrail was **+74.0** (95% CI **[+2.45, +145.55]**), score rate **0.80** (4–1); this is a non-collapse diagnostic only.

Seeds `20264331`–`20264350` and guardrail seeds `20264351`–`20264355` are consumed. There is no advancement and no change to champion defaults.

## Court and implementation

The frozen EX-182 court was Rust depth 2, 1200 ms, 12 candidates, eight requested trials, `equity_score_union`, max-score replies, legacy rollout utility and transitions, uniform rack sampling, spread objective, flat clock, uniform allocator, and exact threshold 6. The one intervention was `search_parallel_rollouts=true`: distribute independent candidate/trial simulations over four Rust workers and reduce completed values in stable order. No PUCT, RAVE, posterior, objective, paired-world, or trial-policy option was enabled. Serial remains the default.

Before implementation, full pytest passed **445 passed, 1 skipped in 428.95s**. Rust release binding build succeeded; Rust unit tests passed **20/20**; focused Python integration tests passed **47/47**; post-change full pytest passed **446 passed, 1 skipped in 447.35s**. Pytest was not run during a Macondo panel.

## Panel diagnostics

| Panel | Games | Mean spread (95% CI) | Score rate | Cap hits | Full depth-2 trials | Depth-1 fallbacks | Worker jobs `[0,1,2,3]` | Mean search ms/decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Screen | 5 | +30.6 [−33.34, +94.54] | .40 | 1/55 (.0182) | 7,627 | 5 | [1,908, 1,903, 1,908, 1,908] | 426.86 |
| Confirm | 20 | −23.45 [−70.93, +24.03] | .25 | 1/231 (.0043) | 31,798 | 26 | [7,950, 7,940, 7,956, 7,952] | 454.83 |
| Hasty guardrail | 5 | +74.0 [+2.45, +145.55] | .80 | 1/58 (.0172) | 7,284 | 12 | [1,824, 1,812, 1,824, 1,824] | 337.95 |

Worker counts balance closely and all 31,798 confirm trials were completed in depth 2. The confirm cap-hit fraction fell to 0.0043, but the strength confirm remained ambiguous and negative. Throughput and reduced cap hits did not yield evidence to promote the policy. Exact endgame diagnostics were screen 1 solve / 12 nodes / 0.019 seconds, confirm 6 / 79,462 / 5.836 seconds, and guardrail 4 / 676 / 0.096 seconds. The 20-game panel took 2,305.75 seconds.

## Timeline forensics

The same-seed confirm replay recorded **474 turns across 20 games**. Replayed final spreads differed from panel spreads by **37.65 points mean absolute error**, **−1.95 points mean signed replay-minus-panel difference**, and a maximum absolute difference of **202 points**. The panel JSON remains authoritative. The screen timeline recorded 118 turns (MAE 49.60, mean signed difference −20.8); the guardrail timeline recorded 115 turns and matched all five panel final spreads exactly.

Among the five most negative replayed confirm games:

1. Seed `20264340` replayed at −287; opponent turns included `IMPASTEd` (84), `OOZIER` (77), and `TEENaGEd` (77).
2. Seed `20264347` replayed at −117; opponent turns included `LAZINESS` (118), `OVErDOG` (94), and `IMAGERY` (85).
3. Seed `20264336` replayed at −74; opponent turns included `TIMBREs` (79) and `NONDRIp` (75) in the opening six turns.
4. Seed `20264346` replayed at −97; opponent turns included `JURAT` (83), `SHOUTIER` (74), and `NIQAB` (58).
5. Seed `20264348` replayed at −87; opponent turns included `LIoNIZER` (101), `MAGNETo` (73), and `rEFRAIN` (70).

These are high-scoring replies, not asserted bingos: the timeline schema does not record tiles placed. They are replay diagnostics only; panel/replay divergence is material on some games.

## Artifacts and reproduction

- Screen panel: `bench-external/EX-238_scrun_20264331_5games.json`
- Confirm panel: `bench-external/EX-238_confirm_20264331_20games.json`
- Guardrail panel: `bench-external/EX-238_guardrail_20264351_5games.json`
- Timelines: `traces/EX-238-screen.jsonl` (118 turns), `traces/EX-238-confirm.jsonl` (474 turns), `traces/EX-238-guardrail.jsonl` (115 turns)

Panels used `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. The screen command used `--experiment-id EX-238 --macondo-opponent macondo-simming --base-seed 20264331 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-parallel-rollouts`. The confirm used the same options with `--games 20`; the guardrail used `--macondo-opponent macondo-hasty-cgp --base-seed 20264351 --games 5`. Each wrote the JSON listed above with `--overwrite`. Timeline replay mirrored depth, cap, trials, candidates, and `--search-parallel-rollouts` for each panel's seed set.

Panel JSON git revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (`24f491e`). The worktree was dirty, so the hash does not contain this implementation. No commit was made.

## Source and next action

The transfer was inspired by Chaslot, Winands, and van den Herik, [“Parallel Monte-Carlo Tree Search,” *Computers and Games* (2008)](https://doi.org/10.1007/978-3-540-87608-3_6). The independent root rollout worker implementation is original; no source code or data tables were copied.

Keep the serial champion configuration unchanged. Close the parallelization hypothesis. Continue rung 13 with a fresh, separately preregistered mechanism; the next survey examines antithetic variates as a Monte Carlo variance-reduction transfer. No seed from this experiment may be reused.
