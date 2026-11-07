# Session 121 — EX-231 ambiguous; EX-232 cross-mask updater in progress

Rung 13 remains uncleared. Continue the NWL23 Macondo ladder mission; do not commit or stop at an ambiguous result.

## EX-231 disposition

The preregistered 20-game confirm was ambiguous: mean -34.35 points (95% CI -78.40..+9.70), score rate .30 (6–14). The screen was +24.6 (95% CI -61.43..+110.63); therefore the confirm was required. Hasty-cgp guardrail was +46.4 (95% CI -55.22..+148.02), score rate .80. All screen, confirm, and guardrail timeline replays are complete. Loss patterns include repeated opponent seven-tile swings, such as JACOBInS/STEElIE, CYCLINGS, dOGFISH, SATIRIZE/SPORULE, and POLYGENE/FEINTEd. Replay and panel outcomes diverge materially, so JSON remains the strength source. Full disposition is in `experiments/EX-231_bingo_quiescence_results.md`.

EX-230 immediately preceding it was crushed on its five-game screen at -43.2 (95% CI -103.3..+16.9), score rate .40. It had no confirm. Both experiments leave rung 13 blocked.

## EX-232 active

Fresh blocks were registered before preregistration/code: screen `20264181`–`20264185`, eligible confirm `20264181`–`20264200`, guardrail `20264201`–`20264205`. Survey: `experiments/M-241_incremental_crossmask_survey.md`; preregistration: `experiments/EX-232_incremental_crossmask_preregistration.md`.

The intervention updates only affected cross-check mask entries after a simulated placement; passes preserve masks. A Rust parity test compares incremental results with full recomputation after a multi-tile crossing and a blank placement. Rust release build succeeded, native suite passed 13 tests, and focused Python tests passed. Pre-change full pytest passed 439 tests with one existing skip in 385.80 seconds; post-change passed 440 tests with one existing skip in 383.98 seconds. The registered five-game screen is ready to run.

Current code work is uncommitted. Native JSON revisions record only `24f491e`; do not claim that hash contains the dirty implementation. No seeds have been used for EX-232 yet.
