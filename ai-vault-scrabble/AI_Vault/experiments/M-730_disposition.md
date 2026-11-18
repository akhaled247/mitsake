# M730 disposition: fixture cohort infeasibility

**Primary family:** Evaluation, utility, and learned value/policy models (streak 1).  
**Status:** stopped at the preregistered fixture gate; algorithm hypothesis untested.

## Result

M730 Tier 1 passed six focused symbolic-ranker tests, Python compilation, and both script CLI checks. The frozen seed-free source frame 7300002-7300021 completed all 20 local Greedy-vs-Random games, but only two games yielded an eligible root; the frozen minimum was five. The collector recorded two public roots and stopped with `QUOTA_FAILURE`. No native depth-2 value calls ran, no labels were generated, and no evolution or analysis ran.

This is cohort/eligibility infeasibility, not evidence for or against symbolic quality-diversity, the program grammar, or strength. Do not inspect/score the two roots, widen the eligibility rule, or replace/retry this frame. The separate Tier 1 smoke seed 7300001 is also retired from M730 fixture use.

## Data and seed disposition

- Preserved fixture root artifact: `M-730_fixture_roots.json`, SHA-256 `1581ea737784466e13c8647adbf5e76a4bdd7ff7536a0d319b5a915adb0017f9`.
- Retire local seeds 7300001-7300021. No label/value artifact exists.
- Proposed development seeds 73001001-73001100 and heldout seeds 73001101-73001200 remain unreserved and unused. They are not authorized as replacement fixtures.
- No Macondo or official benchmark seeds were used. No strength/promotion data were examined.

## Reusable work and limits

The opt-in symbolic feature/evolution prototype and tests remain in `mitsake/scrabble_engine/m730_symbolic.py` and `mitsake/tests/test_m730_symbolic.py`; they are not source-frozen and have not been tested against real action-value labels. The root and label scripts are likewise unfrozen. Any future use requires a new preregistration and fresh cohort. The registered M730 treatment is closed.

## Next

The post-disposition three-family slate selects M731 Search structure and endgame solving: a small, legal Scrabble-specific observation-consistent continuation fixture, with exact hidden-rack enumeration and an independent oracle. Start with a feasibility-only fixture before any target cohort or engine integration. No champion/default/EX-182 change.
