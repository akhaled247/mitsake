# M-1019 — duplicate / integrity stop closeout

**Status:** CLOSED **DUPLICATE / INTEGRITY STOP** / **NO INFERENCE** (2026-12-13).

## Reason

M-1019 proposed toggling existing opt-in `depth2_objective=empirical_win_prob` vs `spread` on a fresh seedless **12×64** serial spread court (**768** sims/arm). That is the **same production root objective** already closed in external exploration:

| Source | Scope |
| --- | --- |
| **EX-275** | `depth2_objective=empirical_win_prob` vs spread; **12×64** Macondo SIMMING court; confirm paired mean **+29.65** (95% CI **[−25.21, +84.51]**), **ambiguous** / **no promotion**; matched-compute gate **fail** (**+12.85%** treatment search time). |
| **EX-276** | `empirical_win_prob` combined with bingo-stratified rack sampling; screen only; compute mismatch / no promotion. |

A new local fixture block does not change the mechanism. The duplicate audit found this overlap **during** an interrupted execute attempt; the route was stopped immediately.

## Interruption and artifacts (outcome-blind)

| Item | Disposition |
| --- | --- |
| Runner process (`m1019_depth2_empirical_win_prob_local_screen.py`) | **none** at closeout (interrupted) |
| `M-1019_profile.json` | **absent** — no valid profile |
| `M-1019_profile.md` | **absent** |
| Partial execute metrics | **not reported** — do not inspect or cite |
| Official Macondo / harness seeds | **not** reserved or invoked |
| Engine source / champion defaults | **unchanged** (no new hunks for M-1019) |
| Fixture cohort **101910007–101910117** | **retired** — no rerun, no retune |

## Provenance retained

- Prereg `M-1019_depth2_empirical_win_prob_local_screen_preregistration.md`
- Runner `mitsake/scripts/m1019_depth2_empirical_win_prob_local_screen.py`
- Tests `mitsake/tests/test_m1019_depth2_empirical_win_prob_screen.py`

## Route rule

Do **not** reopen `empirical_win_prob` on new local fixtures or retune **101910xxx** unless a **materially new**, prospectively preregistered mechanism is identified (not court scale or seed block alone).

## Prior evidence (authoritative)

- `EX-275_empirical_win_rate_results.md`
- `EX-276_bingo_aware_empirical_win_results.md`

## Next

**LOOP ACTIVE — select next** distinct mechanism.