# Session 144 — EX-253 CVaR exploration disposition

**Date:** 2026-11-02  
**Status:** EX-253 complete; rung 13 remains blocked; route to M-269 / EX-254.

## EX-253 outcome

- Treatment screen (`20264901–20264905`): mean spread `+41.2` (95% CI `−49.1..+131.5`), score rate `.40`; CVaR active on 56/62 decisions. Not crushed and activation gate passed.
- Matched control screen (`20264906–20264910`): mean `−11.0` (95% CI `−75.3..+53.3`), score rate `.60`.
- Treatment exploration confirm (`20264911–20264920`): mean `−29.9` (95% CI `−61.7..+1.9`), score rate `.40`; active 115/119 decisions. Ambiguous, not a rung clear.
- Control exploration confirm (`20264921–20264930`): mean `−30.5` (95% CI `−78.0..+17.0`), score rate `.40`; treatment-minus-control `+0.6` (approximate 95% Welch CI `−61..+62`).
- Hasty guardrail (`20264931–20264935`): mean `−40.0` (95% CI `−82.6..+2.6`), score rate `.20`; crushed diagnostic screen.
- All five blocks have JSON; all 35 games have mirrored timeline records. Replay outcomes diverged from live outcomes on 33/35 seeds; use move patterns qualitatively only.

## Verification and source state

- Rust release tests: 34 passed; `maturin develop --release` succeeded.
- Full pytest after implementation: 469 passed, 1 skipped in 484.61s.
- Panels ran serially after pytest. No rung/default promotion and no commit.
- Panel JSON records git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so that hash does not contain the experiment code.
- CVaR was active on 96.6% of treatment-confirm decisions, but treatment and control confirms were nearly identical (`−29.9` versus `−30.5`). The exploration package shows no reliable gain. Do not retune alpha or eligibility on these seeds.

## Artifacts

- Results: `experiments/EX-253_cvar_root_selection_results.md`
- Preregistration: `experiments/EX-253_cvar_root_selection_preregistration.md`
- Survey: `experiments/M-268_cvar_root_selection_survey.md`
- Panels: `experiments/bench-external/EX-253_*.json`
- Timelines: `experiments/traces/EX-253_*_timeline.jsonl`
- Seeds: `docs/plan/benchmark-seeds.md`, EX-253 block.

## Routing

M-268 is complete. M-269 will survey and register a distinct EX-254 package under the post-EX-239 exploration policy. The next fresh seed is `20264936`; reserve all screen, control, conditional exploration confirm, control confirm, and diagnostic guardrail blocks before preregistration. Promotion remains on the frozen EX-182 court.
