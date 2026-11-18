# M634 results: phase-likelihood rack posterior feasibility

**Date:** 2026-11-14. **Primary family:** Belief state, rack inference, hidden-information modeling (substantive streak 1). **Disposition:** collection complete; preregistered phase-coverage gate failed before posterior prediction or label scoring. No rack-prediction, strength, default, or champion inference.

## Collection and label-blind audit

- Seeds 20270863-20270882 produced 20 complete fresh Macondo v0.13.9 SIMMING_BOT games in 586.39 seconds. Panel SHA-256: `62ae93561132242c6b736ef3941ecf1b66e6e1e2ebe437c7f82834894144b7ac`; turn stream SHA-256: `a20e6aeca04f748484c2132e73e07655f73672f4fbe981ddd697de04b20ae8c2`.
- The frozen public replay covered all 20 games and 489 turns and passed board, score, bag, rack-size, and terminal-state checks.
- The pre-label selector found a high-phase state in 20/20 games but a low-phase state in only 14/20. The preregistered minimum is 15 distinct games and 15 states in each phase.
- `m634_predict.py` stopped before calling the posterior or creating a prediction freeze. Its feasibility artifact contains selection metadata only; no rack label or Brier outcome was read. `m634_score.py` was not run.

## Disposition

Classify M634 as **COHORT INFEASIBLE**. The rack-prediction hypothesis remains unadjudicated; there is no primary estimate. Seeds 20270863-20270882 are spent and retired. No replacement states or seeds are permitted under this registration. Preserve the public eligibility counts as a feasibility result, and do not expand the opened cohort or relax the low-phase minimum. Any future test requires a fresh slate, fresh seeds, and a new preregistration.

The feasibility pattern is informative: high-phase opportunity is ubiquitous, while the first eligible nonempty low-phase state appears in only 70% of these games under the frozen selector. This supports a fresh, coverage-focused design with a larger maximum cohort, but does not justify changing M634 retrospectively.

## Artifacts and reproduction

- Diversity slate: `M-634_research_diversity_slate.md`.
- Preregistration: `M-634_phase_likelihood_rack_posterior_preregistration.md`.
- 37-input freeze: `M-634_implementation_freeze.json` (SHA-256 `4b9b41bc18f21f93642e086759566545359578ec6019eade4b0ec2ff97ae0208`).
- Complete collection manifest and raw files: `M-634_collection_manifest.json` and the `bench-external/M-634_macondo_simming_20270863_20games*` artifacts.
- Label-blind feasibility selection: `M-634_label_blind_predictions.json` (status `FAIL_PHASE_COVERAGE`, `metrics_computed=false`). No prediction freeze or scoring output exists.
- Reproduce the label-blind eligibility calculation only from `mitsake/` with `.\.venv\Scripts\python.exe scripts/m634_predict.py`; it refuses to overwrite its artifact.

No M632 outcome was reused. No strength comparison or production change occurred.
