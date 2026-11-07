# Session 122 — EX-232 ambiguous; EX-233 progressive widening preregistered

Rung 13 remains uncleared. Continue the mission; do not commit or stop after the ambiguous panel.

## EX-232 disposition

The incremental cross-mask updater passed exact parity tests, release build, Rust 13-test suite, focused Python tests, and full pytest (440 passed, 1 existing skip; pre-change 439/1). The five-game screen was +9.2 (95% CI -78.72..+97.12), score rate .40, not crushed. The 20-game confirm was **ambiguous** at -2.35 (95% CI -44.00..+39.30), score rate .50 (10–10). No promotion. The hasty-cgp guardrail was adverse/noisy at -41.0 (95% CI -155.36..+73.36), score rate .60; its preregistered guardrail has no separate numerical collapse threshold.

All panel-seed timelines are complete: 116 screen turns, 468 confirm turns, and 119 guardrail turns. The replay frequently diverges from panel JSON, which remains authoritative for strength. Full write-up: `experiments/EX-232_incremental_crossmask_results.md`.

## EX-233 active

Registered before preregistration/code: screen `20264206`–`20264210`, eligible confirm `20264206`–`20264225`, guardrail `20264226`–`20264230`. Survey: `experiments/M-242_go_progressive_widening_survey.md`; preregistration: `experiments/EX-233_progressive_widening_preregistration.md`.

The single intervention begins with the top 4 of the existing 12 ranked roots, exposes one more after each 8 total trials, forces one initial trial for each newly exposed root, and then allocates using the existing PUCT selector. Root cap 12, visit cap 96, and PUCT exploration constant 25.0 are frozen. Baseline full pytest passed 440/1 in 383.98s. Implementation, schedule tests, release build, Rust 14-test suite, focused tests, and full post-change pytest all passed; post suite was 442/1 in 390.05s. EX-233 screen is ready to run.

Panel EX-232 JSONs used git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the tree was dirty, so the revision excludes the experiment implementation. No EX-233 seeds are used yet.
