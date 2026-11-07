# Session 128 checkpoint — EX-237 ambiguous; EX-238 registered

Date: 2026-10-31
Initiative: `NWL23-MACONDO-ELITE`
Formal head: rung 13 `macondo-simming`, still **BLOCKED**.

## EX-237 disposition

Go RAVE-style evidence sharing across root candidates with identical physical rack leaves completed correctness gates and all registered panels. The 20-game confirm was **ambiguous**: mean **−42.2** (95% CI **−86.76..+2.36**), score rate .30 (6–14). It did not clear rung 13. The five-game screen was −19.8 (CI −120.98..+81.38), not crushed; the 5-game hasty diagnostic guardrail was +47.6 (CI −16.54..+111.74).

Rust tests passed 20/20, the release maturin build succeeded, focused tests passed 46/46, and post-change pytest passed **445 passed, 1 skipped**. The subsequent clean pre-change gate for EX-238 passed **445 passed, 1 skipped in 428.95s**.

Screen, confirm and guardrail timelines are complete (114, 514, and 127 turns). Same-seed replays diverged from panel results: confirm mean absolute spread difference 69.5 points, max 175. The panel JSON remains the strength authority. Loss traces repeatedly show large opponent scoring turns; rack-leave value sharing did not estimate those tactical responses well enough.

Evidence: [`EX-237_rack_leave_rave_results.md`](../experiments/EX-237_rack_leave_rave_results.md). Source panel JSONs carry git revision `24f491e`; the worktree was dirty and no commit was made.

## Next iteration: EX-238

After surveying Go MCTS parallelization, EX-238 preregisters four-worker leaf-parallel evaluation of independent rollout jobs under the unchanged 1200 ms decision deadline. The aim is to reduce the confirm's 31.17% cap-hit rate and increase completed useful trial evidence without changing the requested 12-candidate/eight-trial court or candidate value model.

Seeds were registered before the preregistration: screen/confirm `20264331`–`20264350`; hasty guardrail `20264351`–`20264355`. Survey: [`M-247_go_leaf_parallel_rollouts_survey.md`](../experiments/M-247_go_leaf_parallel_rollouts_survey.md). Preregistration: [`EX-238_leaf_parallel_rollouts_preregistration.md`](../experiments/EX-238_leaf_parallel_rollouts_preregistration.md).

The clean pre-change pytest gate is complete. The implementation and post-change gates remain.

Working tree is dirty; do not reset or commit. The rung mission continues.
