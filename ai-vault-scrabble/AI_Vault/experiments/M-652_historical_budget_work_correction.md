# M652 correction: prior equal-clock work found after the proposal

**Date:** 2026-11-15. This addendum supersedes the M652 proposal's implication that a new 1.2-second equal-clock feasibility screen is the next untested step. The M652 per-agent M649 wall audit remains valid; the proposed follow-up was insufficiently reconciled with prior research.

## Prior evidence that changes the route

- **M523:** The pinned helper honored 1.2s and 3.0s contexts in a fixed opening CGP (16/16 `PLAY` responses; medians 1.086s and 3.072s). This did not cover endgame safety.
- **M524:** Already compared a 1.2s Macondo context with a 3.0s control while Mitsake had a 1,200ms total-decision deadline and reserve. The treatment panicked at an endgame after seven completed games: Macondo's solver returned an empty PV after context expiry and `endGameBest` indexed `seq[0]`. One control Mitsake decision also exceeded its registered 1,200ms limit, invalidating paired inference. Seeds 20269648-20269667 are retired.
- **M525/M526:** Mitsake's equal-3.0s total-decision deadline did not receive the preregistered stress exposure on either fresh states or a four-repetition replay of the known slow turn; these results do not establish broad deadline safety.
- **M527:** The 3.0s Macondo context was used in both arms while Mitsake's allowance changed from 1.2s to 3.0s. The treatment-control mean was +23.4 points (paired t95 CI [-56.52,+103.32], 5/10 positive); its preregistered continuation gate failed. It was a clock-sensitivity screen, not an equal-compute strength result.
- **M572:** Independently traced the pinned v0.13.9 endgame deadline path to `Solver.Solve` suppressing a deadline error while the caller unconditionally indexes an empty principal variation. No safe way to keep the exact pinned policy through such endgames was established there.

## Revised decision

Do **not** preregister or repeat the proposed 1.2s total-wall court unchanged. M523-M527 already cover the principal short/equal-clock feasibility and budget-sensitivity questions; M524/M572 identify an unresolved opponent crash, and M527 did not support another 3s-versus-1.2s strength panel. A patched Macondo helper or fallback changes the measured opponent in endgames and must be versioned and labeled as a distinct opponent configuration. Any future court needs a new, explicit opponent definition and a preflight that shows legal endgame responses under the chosen deadline before new seed reservation. Preserve EX-182 and all promotion gates unchanged.

## Source audit quality correction

M652 should also be read with its binary provenance caveat: M649's frozen helper binary reports `vcs.modified=true`, and the actual source at build time was not frozen. The 24s outer watchdog is verified from Mitsake's frozen runner settings. The M649 per-agent wall measurements are directly observed. Internal deadline/thread behavior can be inferred from related source and the M523-M527 artifacts, but not reconstructed with certainty for that exact M649 executable.

## Reproduction references

- `M-523_clock_probe_results.md`
- `M-524_macondo_budget_characterization_results.md`
- `M-525_equal_3s_mitsake_feasibility_results.md`
- `M-526_recorded_overrun_feasibility_results.md`
- `M-527_results.md`
- `M-572_macondo_endgame_panic_source_audit.md`
