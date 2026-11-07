# Session 127 checkpoint — EX-236 crushed, EX-237 registered

Date: 2026-10-31
Initiative: `NWL23-MACONDO-ELITE`
Formal head: rung 13 `macondo-simming`, still **BLOCKED**.

## EX-236 disposition

Chess history-heuristic action ordering in the Rust exact endgame solver passed correctness and quality gates but the screen was **crushed**: mean **−53.6** (95% CI **−123.49..+16.29**), score rate .40 (2–3). No confirm was run. Hasty guardrail mean was **−40.8** (95% CI **−83.28..+1.68**), score rate .20 (1–4). The simming screen had just one exact solve (1,323 nodes / .048 s), so this mechanism had little exposure and did not address opening/midgame loss. Do not promote it.

Screen and guardrail timelines are complete (124 and 122 turns). Full evidence: [`EX-236_history_ordered_endgame_results.md`](../experiments/EX-236_history_ordered_endgame_results.md).

Pre-change pytest passed 444 tests, 1 skipped. Rust passed 18/18, release maturin succeeded, focused endgame/oracle tests passed 7/7, and post-change pytest passed 444 tests, 1 skipped. No floors changed.

## Next mechanism: EX-237

Go RAVE/AMAF is adapted as direct and sibling-shared rollout estimates for candidate moves with identical physical rack leaves. Candidate-specific board-response values remain direct; only final root ranking blends a shared leave-class estimate with the frozen RAVE beta `n_shared / (n_direct + n_shared + 0.04*n_direct*n_shared)`. The fixed EX-182 trial budget and allocator remain unchanged.

Survey: [`M-246_go_rave_survey.md`](../experiments/M-246_go_rave_survey.md). Preregistration: [`EX-237_rack_leave_rave_preregistration.md`](../experiments/EX-237_rack_leave_rave_preregistration.md). Registered seeds: screen/confirm `20264306`–`20264325`, hasty guardrail `20264326`–`20264330`.

Run the EX-237 pre-change full pytest gate from `mitsake/` using `ai-vault-scrabble/.venv` before implementation. Do not run pytest alongside a Macondo panel.

Pre-change gate subsequently passed: **444 passed, 1 skipped in 387.74s**. EX-237 implementation may proceed.

Working tree is dirty; do not reset or commit. No EX-236 confirm exists because the screen was crushed.
