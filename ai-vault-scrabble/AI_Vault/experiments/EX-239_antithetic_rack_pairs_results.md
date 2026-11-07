# EX-239 results: antithetic opponent-rack pairs

## Disposition

**Ambiguous; rung 13 remains uncleared.** The registered 20-game confirm mean was **−22.0** points (95% CI **[−68.84, +24.84]**), with score rate **0.30** (6–14). It does not meet the significant-win or significant-loss rule. No champion default changes.

The five-game screen was **+18.4** (95% CI **[−64.12, +100.92]**), score rate **0.40** (2–3), so the preregistered confirm proceeded. The five-game `macondo-hasty-cgp` guardrail was **−12.4** (95% CI **[−52.43, +27.63]**), score rate **0.50** (2–1–2); this is diagnostic only.

Seeds `20264356`–`20264375` and guardrail seeds `20264376`–`20264380` are consumed. There is no ladder advancement.

## Court and gates

The registered treatment enabled only `search_antithetic_rack_pairs` on the frozen EX-182 Rust court: depth 2, 1200 ms cap, 12 candidates, eight requested trials, `equity_score_union`, max-score replies, legacy rollout utility and transition, uniform rack sampling/allocation, spread objective, exact threshold 6, and the existing score-sacrifice guard. The champion default remains off.

Before implementation, full pytest passed **446 passed, 1 skipped in 439.87s**. The post-change focused tests passed **37/37**, full pytest passed **447 passed, 1 skipped in 395.68s**, the Rust release binding rebuilt successfully, and native unit tests passed **21/21**. The first native test invocation lacked the base Python `PYTHONHOME` and failed during interpreter initialization; rerunning with `PYTHONHOME` set to `sys.base_prefix` passed all 21 tests. No pytest ran during a strength panel.

## Panel diagnostics

| Panel | Games | Mean spread (95% CI) | Score rate | Cap hits | Full depth-2 trials | Depth-1 fallbacks | Antithetic pairs | Pair covariance / correlation | Mean search ms/decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Screen | 5 | +18.4 [−64.12, +100.92] | .40 | 9/56 (.1607) | 7,227 | 509 | 3,344 | +35.67 / +.0460 | 885.09 |
| Confirm | 20 | −22.0 [−68.84, +24.84] | .30 | 58/237 (.2447) | 28,551 | 3,681 | 12,972 | +43.63 / +.0394 | 889.69 |
| Hasty guardrail | 5 | −12.4 [−52.43, +27.63] | .50 | 22/60 (.3667) | 6,777 | 1,151 | 3,320 | +83.57 / +.0641 | 897.84 |

The observed paired outcome correlations were slightly positive in all three panels, rather than negative. This does not support the variance-reduction mechanism in the hypothesis. The confirm completed 28,551 full depth-2 trials and 3,681 depth-1 fallbacks; the panel took 4,016.42 seconds. Average search time was about 890 ms per decision against the 1,200 ms cap.

## Timeline forensics

Same-seed replays completed for all 30 games: screen **129 turns**, confirm **486 turns**, guardrail **116 turns**. The panel JSON is authoritative. Replay spreads differed materially from panel outcomes:

| Panel | Replay MAE | Signed replay-minus-panel mean | Maximum absolute difference |
|---|---:|---:|---:|
| Screen | 141.40 | −6.20 | 321 |
| Confirm | 68.45 | −44.65 | 175 |
| Hasty guardrail | 45.20 | +2.80 | 95 |

The five most negative confirm replay games show recurring high-scoring opponent turns:

1. Seed `20264368`, replay −235: opponent `IPOMoEA` 84 in the opening, `BURNINGS` 158, and `UNShAPED` 89.
2. Seed `20264373`, replay −207: `BELTERS` 74 on the opening turn, `VANGUaRd` 70 in the opening, and `COATTEND` 80 later.
3. Seed `20264375`, replay −165: `NaRtHEX` 98 early and `INDULGER` 149 later.
4. Seed `20264361`, replay −164: `SINOPIE` 74 on the opening turn and `ENLARGED` 83 later.
5. Seed `20264369`, replay −149: `WADDERs` 80 on the opening turn, `URBANITE` 62 early, and `CUTTaGES` 140 later.

These are high-scoring plays, not asserted bingos; the timeline schema does not record tile counts. Replay divergence is material, especially on the confirm, and is not used to replace panel results.

## Artifacts and reproduction

- Screen: `bench-external/EX-239_scrun_20264356_5games.json`
- Confirm: `bench-external/EX-239_confirm_20264356_20games.json`
- Guardrail: `bench-external/EX-239_guardrail_20264376_5games.json`
- Timelines: `traces/EX-239-screen.jsonl` (129 turns), `traces/EX-239-confirm.jsonl` (486 turns), `traces/EX-239-guardrail.jsonl` (116 turns)

All panels used `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`, and `--search-antithetic-rack-pairs`. Screen command: `--experiment-id EX-239 --macondo-opponent macondo-simming --base-seed 20264356 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union`. Confirm used the same court with `--games 20`; guardrail used `--macondo-opponent macondo-hasty-cgp --base-seed 20264376 --games 5`. Each wrote the JSON above with `--overwrite`. Timeline replay mirrored the 2-depth, 1200-ms cap, 12 candidates, eight trials, and antithetic flag.

Panel JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (`24f491e`). The worktree was dirty; the hash does not contain the EX-239 implementation. No commit was made.

## Source and next action

The adaptation was inspired by Veness, Lanctot, and Bowling, [“Variance Reduction in Monte-Carlo Tree Search,” NeurIPS 2011](https://proceedings.neurips.cc/paper/2011/file/d736bb10d83a904aefc1d6ce93dc54b8-Paper.pdf). The sampler is original; no source code or data tables were copied.

Do not promote antithetic pairing. Continue rung 13 under the owner-approved exploration policy: new integrated hypotheses may use up to 6,000 ms per decision and its bounded effort/panel caps, while formal rung promotion remains on the frozen EX-182 reference court and the existing significant-win gate. Register fresh seeds before the next preregistration.
