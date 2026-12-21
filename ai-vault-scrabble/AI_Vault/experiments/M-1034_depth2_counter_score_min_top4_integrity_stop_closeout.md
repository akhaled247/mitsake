# M-1034 — interrupted execute / integrity stop closeout

**Status:** CLOSED **INTERRUPTED_NO_INFERENCE** (2026-12-13).

## Observable reason

Prospective local screen for opt-in `depth2_inner_eval=counter_score_min_top4` vs `score` on fixtures **103410007–103410117**. Prior session completed native rebuild, focused pytest (**3 passed**), and runner `--validate-only` (**integrity_ready**). A single `--execute` run was started and ran for several minutes; the OS runner process then disappeared without writing `M-1034_profile.json` or `M-1034_profile.md`. The supervising Cursor shell became idle and was interrupted before returning diagnostics. **No recoverable stdout/stderr or partial profile artifact** remains in the vault tree for that invocation.

**Root cause (structural):** the M-1034 runner writes the profile **only after all 12 positions finish**; an mid-run kill leaves no durable outcome artifact. This is not evidence for or against the hypothesis.

## Disposition

| Item | Disposition |
| --- | --- |
| Fixture cohort **103410007–103410117** | **RETIRED** — never rerun, no retune, no overwrite |
| `M-1034_profile.json` / `.md` | **absent** — no valid profile |
| Partial position metrics | **not reported** — no inference |
| Official Macondo / harness seeds | **not** invoked (**20301475** unchanged) |
| Hypothesis verdict | **none** — follow-on **M-1035** on fresh **103510xxx** cohort only |

## Provenance retained

- Prereg `M-1034_depth2_counter_score_min_top4_local_screen_preregistration.md`
- Selection `M-1034_source_selection_analysis.md`
- Runner `mitsake/scripts/m1034_depth2_counter_score_min_top4_local_screen.py` (**execute permanently disabled**)
- Tests `mitsake/tests/test_m1034_depth2_counter_score_min_top4_screen.py`

## Route rule

Do **not** invoke **103410xxx** or re-enable M-1034 execute. Bounded re-test of the same mechanism requires **M-1035** (or later) prospective preregistration with a distinct fixture block and RNG salts.