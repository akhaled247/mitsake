# M608 retry1 scoring integrity amendment

**Date:** 2026-11-14  
**Status:** scoring completed; preregistered confirmation invalid due phase replay mismatch. No strength inference.

## Frozen protocol and outcome

The 19-position label-blind Phase A prediction set was frozen before scoring. Phase B ran the same helper, fixtures, and configuration with each known true leave supplied only to the helper's diagnostic scorer. The pre-registered requirement was exact Phase A/Phase B decision-telemetry parity.

All 19 calls returned successfully, passed history parity, completed both requested mini-simulations, and matched Phase A on inferred-rack count, posterior count, and posterior completeness. However, exact search details matched only 8/19; chosen move matched 14/19. Therefore Phase B did not score the frozen Phase A predictions, and the primary predictive estimate is invalid under the preregistration. No rows were filtered or replaced.

The observed Phase B LiftBits mean was -0.1167 with game-cluster bootstrap 95% interval [-0.4709, +0.1694]. This is descriptive output from the second stochastic/time-bounded call, not a valid confirmation or rejection of the frozen-prediction hypothesis. The cost gate also failed: 15/19 rows had two completed simulations and inference under 2.25s; the registered 80% threshold requires 16/19. All calls passed the helper/process/history checks.

## Diagnosis

The experiment falsifies the assumption that the context-bound helper call can be replayed exactly under a fixed seed and nominally identical inputs. Since posterior summary counts stayed stable while detailed search output and some chosen moves changed, the current telemetry is insufficient to determine whether posterior contents, action-search Monte Carlo, deadline scheduling, or a combination caused the divergence. The helper's seeded inference is not established as deterministic at the level required by this scoring design.

The result does **not** establish that budget-2 rack inference predicts worse than its prior. It also does not justify a repeat on these now-opened labels. The fresh 20-game collection and 19 fixtures remain valid archival artifacts; seed 20270439 was excluded before predictions after its target label was exposed during fixture debugging.

## Artifacts and reproduction

- Preregistration: `M-608_fresh_budget2_rack_prediction_confirmation_preregistration.md`
- Frozen prediction rows: `M-608_retry1_prediction_rows.json`
- Scored diagnostic rows: `M-608_retry1_scoring_rows.json`
- Summary: `M-608_retry1_results.json`
- Input freeze: `M-608_retry1_scoring_freeze.json`
- Scoring code: `mitsake/scripts/m608_score_budget2.py`
- Reproduce the recorded scoring run only: `python mitsake/scripts/m608_score_budget2.py` (the script refuses to overwrite artifacts).

The preregistered result is **INVALID / NO PREDICTIVE CLAIM**. No product defaults, champion, or promotion status changed.

