# M796 preregistration: fresh six-ply screen with sleep-aware collection

**Status:** registered before implementation of the collection power guard; no M796 seeds reserved or invoked. M795 remains closed and its entire seed block remains retired.

## Reason for this fresh screen

M795 passed its six-ply correctness and seedless feasibility gates, but its first competitive cluster did not produce a complete adaptive panel. Windows event logs show the laptop entered Modern Standby at 06:45:34 local and exited at 09:25:07. `QueryPerformanceCounter`, used by Python `time.perf_counter()`, includes standby time, so the 900-second arm watchdog correctly stopped the suspended process after wake. The M795 screen has no strategic outcome and is neither a falsification nor a selection. See `M-795_watchdog_diagnosis.md`.

M796 is a fresh-seed repeat of that untested competitive comparison. The algorithm, opponents, strengths gates, and wall limits stay fixed. A reversible system-required execution-state request and an AC-power check address the observed interruption. Windows explicitly says the request does not override the user's lid-close or power-button behavior; any resulting suspension still consumes the registered wall budget and stops the screen.

## Hypothesis and arms

**H1:** In positions with 9-14 unseen tiles, six alternating post-root plies (opponent, us, opponent, us, opponent, us) capture additional late tactical replies and improve general game spread against pinned Macondo v0.13.9 SIMMING_BOT relative to fixed depth two.

- **Control:** frozen M752 package: NWL23, 12 root candidates, 16 trials, depth two, 6,000 ms rollout cap, `equity_score_union`, 16 Mitsake workers, uniform hidden-rack sampling, max-score reply, legacy spread utility, uniform allocation, flat clock, legacy-fixed parallel worker, exact-endgame threshold 6.
- **Treatment:** identical package, except depth six when unseen count is 9-14 and depth two elsewhere. The six-ply implementation passed M795 fixed-world serial/parallel parity and transition invariants.
- **Opponent:** pinned Macondo v0.13.9 SIMMING_BOT, 16 simulation threads; NWL23, standard rules.
- Preserve seat swaps, initial racks and ordered bag. Alternate arm order by cluster seed.

## Strength and resource criteria

Use eight fresh cluster seeds **20297477-20297484**, two seat-swapped games per arm per cluster (64 total games). Require at least seven integrity-valid clusters. Apply the M795 gates unchanged:

1. Treatment-minus-control mean spread at least +8 points, with two-sided 95% seed-cluster t lower bound greater than zero.
2. Treatment absolute mean spread at least +10 points, with two-sided 95% cluster t lower bound greater than zero.
3. One-sided 95% upper bound on mean log treatment Mitsake decision-wall / Macondo decision-wall ratio less than zero.

All three gates are conjunctive. Report process CPU, helper CPU, decision wall, game wall, effective-depth counts, cap/fallback counts and uncertainty. Equal worker counts do not imply equal compute. A pass is development-screen evidence only; it cannot promote a default or champion. A fresh confirmation needs its own preregistration and untouched seeds.

Keep the per-arm 900-second watchdog, 1,900-second cluster bound and eight-hour total collection bound. First integrity failure stops collection; no retry, replacement, pooling or outcome analysis below seven valid clusters. Preserve the registered watchdog as elapsed wall time, including sleep. Do not analyze game outcomes until all collection is complete or stopped under the frozen rule.

## New sleep and power gates

Before seed reservation:

1. Verify the native extension, Macondo executable/helper, NWL23 assets, runner argv/cwd and exact two-arm CLI configuration with a zero-game preflight.
2. Require Windows AC-line status to report online. If AC state is unknown/offline, stop before reserving seeds.
3. Exercise `SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)` in a bounded seedless diagnostic; record the accepted prior state and explicitly restore it. The collector must set the request for the duration of collection and restore the prior state in `finally` on success, stop or exception.
4. Confirm by source and a bounded run that the request is released even when the collector aborts before starting a game. Do not alter the system power plan or override a lid-close/power-button action.
5. Freeze source/config/assets, verify seeds do not overlap retired blocks or prior use, and create a separate reservation only after all gates pass.

If AC status or the execution-state request fails, do not reserve or invoke any M796 seed. If Modern Standby occurs anyway, count elapsed wall and stop on the first integrity failure; all reserved M796 seeds then retire.

## Falsification and interpretation

Only an integrity-valid comparative spread interval whose upper endpoint is at or below zero contradicts H1 for this package. A confidence interval crossing zero is inconclusive. A watchdog, power interruption, helper-coverage gap, incomplete panel, implementation defect or failed AC/power guard is an operational or implementation failure, not strategic falsification. Do not select or promote on positive mean alone.

## Provenance

Macondo phase-horizon reference: v0.13.9 `ai/bot/elite.go`, https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go. Windows timer reference: QueryPerformanceCounter includes standby/hibernate time, https://learn.microsoft.com/en-us/windows/win32/sysinfo/acquiring-high-resolution-time-stamps. Windows execution-state reference: SetThreadExecutionState requests active work but does not override lid-close or power-button actions, https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-setthreadexecutionstate. No external code or lexicon data is copied.
