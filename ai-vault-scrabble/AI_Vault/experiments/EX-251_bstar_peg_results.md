# EX-251: B*-style best-first PEG allocation — results

**Disposition:** closed at the preregistered crushed-screen and activation/fidelity gates. No exploration confirm, formal confirm, or guardrail ran. Rung 13 remains blocked.

**Preregistration:** [EX-251 B* PEG preregistration](EX-251_bstar_peg_preregistration.md)  
**Mechanism survey:** [M-266 B* survey](M-266_best_first_bstar_survey.md)  
**Timeline traces:** [treatment](traces/EX-251_treatment_replay.jsonl), [control](traces/EX-251_control_replay.jsonl)

## Screen results

| Arm | Seeds | Spread by seed | Mean spread (95% CI) | Record / score rate | Cap-hit | Wall time |
|---|---|---|---:|---:|---:|---:|
| B* treatment | 20264816–20 | +35, −250, −46, −12, −22 | −59.0 [−156.1, +38.1] | 1–4 / .20 | .4407 | 803.8 s |
| Matched control | 20264821–25 | +61, +57, +55, −193, −15 | −7.0 [−102.2, +88.2] | 3–2 / .60 | .5968 | 1062.2 s |

The treatment is crushed by the preregistered mean-spread rule (≤−40). It also failed all positive B* activation requirements: two finalist expansions and 24 bound updates were recorded, but there were **zero physical PEG worlds completed**, zero proof terminations, and zero invalid-interval events. PEG fell back twice. The control ran without PEG, as registered. The treatment’s per-game wall times were 119.5–249.1 seconds; the control’s were 160.1–307.7 seconds. The independent five-game arms are descriptive only and are not a rung comparison.

## Replay audit

Same-seed timelines completed for all ten panel games: 122 treatment turns and 121 control turns. Replay and panel outcomes differed in sign on treatment seeds 20264816 and 20264818; they stayed on the same side of zero on the other three treatment seeds and all five control seeds. Magnitudes changed substantially, including treatment seed 20264817 (panel −250, replay −52), confirming that these replays are diagnostics rather than outcome reproductions.

Replay-supported observations (not causal claims):

- On treatment seed 20264817, the search replay opened with ABBE for 28 and Macondo replied with OVARIAL for 78; later Macondo bingos included SERVANT (70) and ENZYMES (96). The panel loss was −250, while the replay ended at −52.
- On treatment seed 20264819, the replay opened with PEONIES for 74 and Macondo answered EXITED for 44; the replay finished at −14 and the panel at −12.
- Treatment seed 20264818 was negative in the panel (−46) but positive in replay (+48); its replay included the search bingo DrUNKEN for 79. This sign change prevents attributing the panel loss to a stable replay pattern.
- Control seed 20264824 was a stable large loss: −193 in the panel and −192 in replay, after JURY for 41 and FORB for 18 in the opening sequence.
- Control seed 20264822 remained positive in both runs (+57 panel, +24 replay); its replay included RILIeVI for 85.

The replay records `court.overrides.ms_cap=6000`, which is the value passed into the replay agent. The trace’s top-level `court.search_rollout_depth_ms_cap` remains the EX-182 default 1200 because the timeline recorder does not update that echo field from overrides. The panel JSON independently confirms the actual 6000 ms court. Treat the top-level replay echo as stale metadata.

## Reproducibility and gates

The treatment command used `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `--base-seed 20264816 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-peg1-iterative-tt`. The control used base seed `20264821`, the same court settings, and no PEG flag. JSON artifacts are `bench-external/EX-251_treatment_screen_20264816_5games.json` and `bench-external/EX-251_control_screen_20264821_5games.json`.

The preregistered conditional exploration confirms were not run because the treatment was crushed and no B* root separation, completed world, or changed B* selection occurred. The formal EX-182 confirm and hasty guardrail were also not run. Their registered seed blocks `20264826–20264850` are unavailable for recycling. Screen blocks `20264816–20264825` are consumed.

`maturin develop --release` succeeded. Rust release tests passed 31/31, including the exhaustive finite-world B* fixture. Full Rust-mode pytest passed **467 passed, 1 skipped** in 506.94 s after the implementation and fixture changes. Both panel JSON files record git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so that revision does not include this implementation. No commits were made.

## Next action

Close M-266 and replace the finalist-only completion gate with a newly preregistered incremental PEG-world mechanism. EX-251’s evaluator produced no completed physical worlds under its available stage-one time; the next package must expose each fully evaluated world as it completes and preserve the unchanged stage-zero action whenever no candidate is separated. Register fresh seeds and preregister EX-252 before changing code. Keep the post-EX-239 exploration policy and frozen EX-182 promotion bar.
