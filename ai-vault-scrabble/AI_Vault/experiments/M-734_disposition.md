# M734 disposition: standard-budget profile reply confirmation

**Date:** 2026-11-19. **Primary family:** Opponent action/reply (family streak 1 after M733 Other). **Status:** STOPPED at Tier 2 feasibility; no strength inference.

## Outcome

The seed-free fixture used the preregistered standard Macondo helper ceilings (HASTY 180s, SIMMING 600s), two local game seeds, and a 420s child cap. All four HASTY arm panels completed. The first SIMMING panel (`max-score`) reached the 420.36s supervisor timeout and did not produce a panel JSON. Three SIMMING treatment panels were not launched. The one-shot fixture run elapsed 606.80s and stopped immediately on failure. The worker tree was terminated and reaped; no M734 process remains.

Tier 2 therefore fails the preregistered complete-matrix feasibility gate. Four completed HASTY fixture panels are preserved but quarantined; no score, spread, paired contrast, or treatment outcome was inspected or analyzed. This does not establish that 600 seconds fixes M732's helper failure, and it does not test M704's strength hypothesis. A helper request ceiling, a game-level deadline, and whole-panel wall time are different resource limits; the observed SIMMING panel exceeded its frozen child budget. M732's 12-second helper override remains the source-verified cause associated with its timeout/panic path, but neither M732 nor M734 provides a competitive result.

No M734 Macondo target seed was reserved or invoked. Proposed seeds 20296938-20296997 remain unused; the next fresh Macondo seed is 20296938. Retire local fixture seeds 7340001-7340002 after this one-shot invocation. No production/default/champion/EX-182 change.

## Artifacts

- Preregistration: `M-734_profile_reply_fresh_confirmation_preregistration.md`
- Pre-data fixture amendment and reservation: `M-734_preregistration_amendment01_fixture.md`, `M-734_tier2_fixture_reservation.json`
- Tier 1: `M-734_tier1_validation.json` (27 focused tests passed)
- Source/runtime freeze: `M-734_tier2_freeze.json`
- One-shot terminal manifest: `worker-state/M-734-tier2/manifest.json`
- Terminal disposition fields and hashes: `M-734_tier2_disposition.json`
- Four completed panel JSONs are under `bench-external/M-734_tier2_macondo-hasty_*.json`; do not open for scores or analyze them.

## Decision

Do not relax the 420s child cap or expand the fixture after observing this failure. M734 is infeasible under its registered Tier 2 settings and stops before target reservation. The registered profile-conditioned competitive hypothesis remains unadjudicated. The next direction is selected from a fresh three-family slate in `M-734_post_disposition_three_family_slate.md`.

## Invocation note

The one-shot Tier 2 runner was invoked as `.venv/Scripts/python.exe scripts/m734_tier2.py --help`. The script did not define an argument parser and ignored the extra flag, so it proceeded with the already-reserved fixture. This did not invoke any target seed, and the fixture's 420s/3,600s supervisors remained active. Record this as an avoidable CLI-interface defect; the terminal manifest and worker state preserve the actual execution. Do not invoke the runner again.
