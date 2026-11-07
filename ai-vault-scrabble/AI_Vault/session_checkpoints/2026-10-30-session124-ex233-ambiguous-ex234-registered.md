# Session 124 — EX-233 ambiguous; EX-234 registered

Rung 13 remains blocked. Continue the mission; do not commit.

## EX-233 disposition

- Screen: 5 games, mean **+41.00**, 95% CI **[-89.68, +171.68]**, score rate **0.60** (3–2); not crushed, not a clear.
- Confirm: 20 games, mean **+16.95**, 95% CI **[-33.07, +66.97]**, score rate **0.45** (9–11); ambiguous, no promotion.
- Guardrail vs `macondo-hasty-cgp`: 5 games, mean **+20.60**, 95% CI **[-62.47, +103.67]**, score rate **0.60** (3–2); noisy diagnostic.
- Confirm diagnostics: 239 decisions; 35 cap hits / 239 (**0.1464**); 20,306 complete depth-2 trials; 35 depth-1 fallbacks; 913.76 ms mean search per decision; 17 exact endgames / 1,764,213 nodes / 48.04 seconds; all 12 roots active.
- Timeline files: `EX-233-screen-timeline.jsonl` (107 turns), `EX-233-confirm-timeline.jsonl` (463 turns, exactly seeds 20264206–20264225), and `EX-233-guardrail-timeline.jsonl` (122 turns). Confirm replay was resumed per seed after a host-session interruption; the original partial file ended at 20264218, then seeds 20264219–20264225 were replayed into separate part files and appended. Seed/row validation passed.
- Results: `experiments/EX-233_progressive_widening_results.md`; JSON revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (tree dirty, EX-233 changes are not in that hash).

## EX-234 start

- Registered before prereg/code: screen `20264231–20264235`, eligible 20-game confirm `20264231–20264250`, diagnostic hasty guardrail `20264251–20264255` in `docs/plan/benchmark-seeds.md`.
- Survey: `experiments/M-243_board_conditioned_bingo_threat_survey.md`, based on Heuri's board-dependent bingo feasibility indicator. Only the published mechanism is adapted; its paper is all-rights-reserved, and no source or data table is copied.
- Preregistration: `experiments/EX-234_board_conditioned_bingo_threat_preregistration.md`. Primary intervention: board-conditioned bingo-class rack stratification, with four of eight trials in each candidate-specific stratum and exact-mass weighting; trial payoff remains unchanged. This differs from EX-226's board-agnostic bingo class.
- Pre-change pytest: **442 passed, 1 skipped in 507.74s**. No panel overlapped with the gate.
- Next: inspect feasibility of exact legal bingo-rack signatures from the Rust move generator; write focused exhaustive tiny-bag tests; release build and full post-change pytest before any panel. If the exact support is too costly or cannot preserve exact weighting, revise the implementation before panel use.

## Routing

`tasks/todo.md`, `tasks/plan.md`, `S4_ladder_state.md`, `AGENT_CURRENT.md`, and `benchmark-seeds.md` now route to M-243 / EX-234. Latest rung evidence remains ambiguous; do not advance to rung 14 without a preregistered significant-win confirm.
