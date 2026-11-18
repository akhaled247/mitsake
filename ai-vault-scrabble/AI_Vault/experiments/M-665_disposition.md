# M665 disposition: exact-regret oracle infeasible

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (registered streak 1).  
**Status:** formally disposed as inconclusive due to oracle compute infeasibility. No treatment-effect or strength conclusion.

## Evidence

The frozen public-state cohort was collected and audited: 400 development games (9,081 turns) and 600 held-out games (13,720 turns). Public root extraction yielded 173 primary development game groups and 251 primary held-out groups. The held-out root/value file remains unopened for action and oracle evaluation; its roots are public, predeclared states only.

The first analysis implementation produced 173/173 invalid rows from a stale reference after the oracle refactor; no exact regrets were produced. A compact exact state implementation then passed its canonical transition fixture and an additional value-blind legal-state parity check. Despite that correction, the independent Python exact oracle did not complete a single root within the available development execution budget: the amended alpha-beta attempt ran for about 260 CPU seconds before interruption, with no complete root value or valid paired regret row. The earlier unpruned probe also exhausted 5,000 nodes on one root in 7.1 seconds. The saved `development/paired_results.json` contains the invalid first-attempt records and is not strength or regret evidence. Frozen source verification and focused implementation tests passed.

## Interpretation and restrictions

This falsifies the registered *oracle-feasibility path at the available Python implementation and budget*. It does not falsify threshold eight, show that native solving is too slow in live play, or establish a strategic effect. The exact-regret hypothesis remains unadjudicated. Do not rerun the same Python oracle, tune its results, access held-out action/oracle values, replace seeds, or promote threshold eight from these artifacts. Preserve all M665 seeds, freezes, raw inputs, root artifacts, invalid rows, and interruptions. The M665 held-out cohort is retired from value evaluation under this preregistration.

The next slate may test the preregistered threshold-eight mechanism through a separate fresh, compute-matched strength endpoint. That would be a new experiment with no M665 seed reuse and would not inherit an official EX-182 promotion claim: its common 2-second decision deadline differs from the frozen court.

## Reproduction / audit

- Collection and root artifacts: `M-665_data/`
- Preregistration and amendments: `M-665_threshold8_exact_endgame_preregistration.md`, `M-665_budget_amendment.md`, `M-665_source_correction_amendment.md`
- Final source freeze: `M-665_data/corrected_implementation_freeze_retry5.json`
- Last attempted development analysis freeze: `M-665_data/development/analysis_freeze_retry3.json`
- First invalid rows and frozen zero-group disposition: `M-665_data/development/paired_results.json`, `development_disposition.json`
- Focused verification: `cd mitsake; .\.venv\Scripts\python.exe -m pytest tests/test_m665_endgame.py --tb=line --override-ini addopts= -q`

Do not interpret the command's focused tests as evidence of solver tractability on the captured cohort.
