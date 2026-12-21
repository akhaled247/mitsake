# M-1012 closeout — depth-2 `opp_leave_min_top4`

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13).

## Verdict

One bounded local screen completed (~992 s host wall). Profile `M-1012_profile.json` / `M-1012_profile.md`.

| Gate | Result |
| --- | --- |
| Repeatability / fixed 768 sims / legal moves | **pass** |
| Control opp-leave activation (instrumentation) | **fail** — see note |
| Treatment activation ≥ 6/12 | **pass** (12/12 on stored field) |
| Action change ≥ 3/12 | **fail** (**1/12**) |
| Mean held-out regret reduction ≥ 0.25 | **pass** (+**0.831**) |
| Wall geo ≤ 1.35, worst ≤ 2.0 | **pass** (geo **1.001**, worst **1.215**) |

**Disposition:** scoped revert of M-1012 `opp_leave_min_top4` engine hunks; runner/tests/profile/prereg retained.

## Instrumentation note

Runner used `after − before` on `last_opp_leave_min_top4_nonmax_activation_count()`. Native search **resets** the counter at call entry, so `before` captured pre-reset cumulative state from the prior arm and produced **negative** control deltas on later positions. The `control_opp_leave_min_zero` gate **failed for measurement wiring**, not necessarily mechanism bleed-through. Future screens should use the **post-`choose()` counter only** (post-reset per decision) or a stats field returned with `SearchStats`.

## Effect (descriptive; integrity-limited)

- Action change **1/12** — primary effect gate fail; regret proxy alone does not support advance.
- Wall cost ~neutral vs control on this court.

## Next

Select another **distinct** source-backed mechanism (not M-1007/M-1011/M-1012 reply-top-4 retunes on these cohorts). **Macondo:** **M-1008** completed an integrity-clean **v0.13.8** `macondo-level5-prob` rung-12 panel (seeds **20301395–20301434** **CONSUMED**); higher **SIMMING/elite** routes remain blocked by **context-deadline** integrity failures. Retained opt-in **M-1005** partial CRN for future external panels only under fresh preregistration.