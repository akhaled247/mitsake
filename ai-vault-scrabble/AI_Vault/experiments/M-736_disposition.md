# M736 disposition: shared-frontier batch evaluator

**Date:** 2026-11-19. **Primary family:** Search structure and endgame solving (streak 1 after M735 Root). **Status:** feasibility gate passed; no playing-strength inference.

## Integrity and execution

The preregistered fixture captured six fresh public roots from local NWL23 games, with two roots in each fixed branching stratum: 12-99, 100-299, and 300+ legal plays. The one-shot runner completed in 113.15 seconds; each of six per-root workers completed under its 180-second cap. Public views remained unchanged and no opponent racks or game outcomes were retained. The independent M736 audit passed freeze, reservation, cohort, branch quota, worker, timing, and aggregate-metric checks.

Fixture seeds 7360001-7360004 and 7360014-7360015 were used. Retire the entire frame 7360001-7360020, including unused seeds; no replacement. No Macondo target seed used; next fresh remains 20296938.

## Results

The batch matrix returned bit-identical values to the scalar evaluator for all 12 actions x 8 common worlds on every root, including all warmed and timed repetitions. Public state was unchanged. Median scalar/batch throughput ratio across six roots was **5.386x**; the lowest per-root ratio was **3.503x**. Every root exceeded the 1.0x floor, and all three branching strata improved.

| Branch stratum | Legal-play counts | Per-root throughput ratios |
|---|---|---|
| low | 31, 62 | 6.918x, 5.830x |
| medium | 101, 105 | 6.322x, 4.941x |
| high | 419, 449 | 3.503x, 4.212x |

The frozen gate (bit-exact parity, median >=1.25x, no root below 1.0x) passed. This confirms the repeated root parsing/cross-mask/legal-play generation is a material cost in the frozen scalar diagnostic. It does not establish stronger moves or faster production SearchAgent decisions. The new native entry point remains research-only; no production defaults, champion, official Macondo ladder, or EX-182 criteria changed. A separate equal-wall playing-strength experiment is required before treating the speed gain as strategic progress.

## Reproduction

Run `cd mitsake; .venv/Scripts/python.exe scripts/m736_audit.py` to verify archived artifacts. Primary records: `M-736_tier2_results.json`, `M-736_fixture_roots.json`, `M-736_integrity_audit.json`, `M-736_source_freeze.json`, `M-736_fixture_reservation.json`, and `worker-state/M-736-fixture.worker.json`. Per-root worker states are under `worker-state/M-736/`. Do not rerun the one-shot fixture frame.
