# M-1013 closeout — integrity stop (unauthorized pre-execute probe)

**Status:** CLOSED **INTEGRITY STOP** / **NO INFERENCE** (2026-12-13).

## Verdict

Prospective prereg and runner were registered for depth-2 `static_equity` vs `score` on fixtures **101310007–101310117**. **No** registered `--validate-only`, `--execute`, or profile was completed. Before any authorized invocation, an **unlisted** `python -c` probe called `SearchAgent.choose()` on the same fixture seeds to print action-change counts. That probe was **stopped** by the owner.

| Item | Disposition |
| --- | --- |
| `M-1013_profile.json` | **absent** — never written |
| Official Macondo seeds | **not** invoked |
| Engine default / champion | **unchanged** (no new hunks committed for M-1013) |
| Fixture cohort **101310xxx** | **retired** — no rerun, no retune, no partial output use |
| Prereg, runner, tests | **retained** as provenance only |

## Integrity rule

Do **not** inspect or report partial probe output. Do **not** invoke M-1013 evaluation seeds except under a **new** prospective route with a **fresh** fixture block.

## Next

Select a **distinct** mechanism (not `static_equity` / M-1013 retune). **Macondo:** M-1008 v0.13.8 rung-12 panel remains valid evidence; **SIMMING/elite** context-deadline routes stay blocked.