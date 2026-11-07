# Session 154 checkpoint — EX-262 disposition; M-280 route

**Date:** 2026-11-04 (America/Chicago)  
**Initiative:** `NWL23-MACONDO-ELITE`  
**State:** Rung 13 remains BLOCKED. EX-262 was inconclusive, the feature remains default-off, and the next task is M-280 live panel move/reply telemetry.

## EX-262 result

- Treatment screen seeds `20265431–20265435`: mean +54.8 (95% CI −40.92..+150.52), 3–2.
- Control screen seeds `20265436–20265440`: mean −83.8 (−193.92..+26.32), 2–3.
- Treatment confirm `20265441–20265460`: mean −26.35 (−71.74..+19.04), score rate .30, 6–14.
- Control confirm `20265461–20265480`: mean +16.25 (−30.06..+62.56), score rate .60, 12–8.
- Treatment minus control: −42.60; approximate independent-arm Welch 95% CI −109.6..+24.4. No significant gain or loss; no promotion.
- The treatment averaged 7,074.660 ms/search decision with .7029 cap hits, versus 5,494.358 ms and .4333 for control. The nominal 6,000 ms match failed, so do not present this as a clean equal-compute contrast.
- Paired confirm wall time was 11,947.7 seconds (3h 19m 8s), within the four-hour cap. Screens and confirms completed without truncation.
- Same-seed confirm replays completed for 478 treatment and 473 control turns. Replay/live mean absolute divergence was 73.00 and 65.05 spread points/game; replay sign mismatch was 5/20 and 3/20. Replay move sequences do not establish live loss causes.
- Seeds `20265431–20265480` were run and consumed. Conditional guardrail `20265481–20265485` was not run and is retired. Next fresh seed: `20265486`.

Authoritative report: [`EX-262 results`](experiments/EX-262_strategic_action_abstraction_results.md). The panels ran at HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466` with a dirty worktree. No commit was made. Existing post-EX-262 gates from the preceding session were Rust release build/tests (49 passed) and Python pytest (489 passed, 1 skipped); this disposition changed documentation only and ran no tests.

## Routing

- Closed M-279 and updated `tasks/todo.md`, `tasks/plan.md`, `S4_ladder_state.md`, `AGENT_CURRENT.md`, and the seed ledger.
- Opened M-280: survey and preregister panel-time telemetry for actual selected moves, opponent replies, score/spread transitions, public board context, and search diagnostics. Validate turn/seat alignment and record completeness before fitting or calibrating an exposure penalty.
- Preserve the owner-approved post-EX-239 limits: coherent integrated packages are allowed; exploration up to 6,000 ms/decision; up to 8 hours/hypothesis; screens capped at 2 hours and 20-game exploration confirms at 4 hours. Formal promotion remains the frozen EX-182 significant-win rule.
- Next fresh seed block begins at `20265486`; reserve it before preregistering any data-collection panel.
