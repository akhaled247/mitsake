# M-1020 closeout — symmetric root dedup at 12×64 @ 1200 ms (opening fixtures)

**Status:** **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Not Macondo strength; champion defaults unchanged.

## Court vs mechanism

- **Mechanism:** existing opt-in `search_depth2_symmetric_root_support` (same primitive as **M-951–M-959 / EX-182**).
- **Experiment:** first registered **serial 12×64 @ 1200 ms** screen on **zero-ply `Game.new` openings** (fixture revision 2026-12-13); targets M-951 **empty-board duplicate-root** bottleneck, not midbag boards where symmetry is absent.
- **Uncertainty:** held-out 32-rack spread regret is a local proxy; zero root action changes despite full orbit dedup under cap means the preregistered effect gates do not support retain on this court.

## Verdict

| Gate | Result |
| --- | --- |
| Opening zero-ply empty board (12/12) | pass |
| Repeatable actions (12/12) | pass |
| All root moves legal | pass |
| Treatment `symmetric_board` 12/12 | pass |
| Treatment `orbits_removed > 0` ≥10/12 | **12/12** pass |
| Root action change ≥3/12 | **0/12** **fail** |
| Mean held-out spread regret reduction ≥0.25 | **0.0** **fail** |
| Root wall geomean ratio ≤1.35 | **0.960** pass |
| Worst wall ratio ≤2.0 | **1.090** pass |

**Profile:** `M-1020_profile.json`, `M-1020_profile.md`; native pyd SHA `9cc9518e976387ff5f82a873ef2de2dd68c133491b39790e98645fe67bc5f360` at execute time; worktree `cf6cd80f` (dirty).

Dedup **activated** on every opening (orbit removal observed 12/12), but treatment matched control on **all** root actions and held-out regret; no advance per preregistration.

## Scoped revert

M-1020-only **12×64 @ 1200** eligibility and Python symmetric telemetry exports removed from `agents.py`, `search.rs`, `lib.rs`. Runner, tests, prereg, and profile retained. Do **not** retune **102010xxx** or re-invoke this cohort without a materially new prereg.

## Next

Select a **distinct** source-backed mechanism (LOOP ACTIVE). Phase-2 Macondo for symmetric-root dedup would still require fresh prereg + seeds **20301475+** even if a future local screen passed.