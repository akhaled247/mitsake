# M611 budget-2 inference predictive confirmation

**Classification:** integrity passed; predictive gate inconclusive. No playing-strength inference.

M611 tested whether context-bound budget-2 inference improves true-leave probability on fresh NWL23 trajectories. The first collection block was retired before analysis because global Python loaded a stale native extension. Retry1 used fresh seeds and the pinned repository virtualenv. The failed block and retry are kept separate.

## Registered result

| Gate or metric | Result |
| --- | --- |
| Fresh retry1 collection | 20 games, 515 turns; all collection hashes and replay checks passed |
| Eligible target states | 20 distinct game groups; all acting-rack truth checks passed |
| Prediction/scoring calls | 60 label-blind + 60 labelled calls |
| Inference-specific integrity | **Passed** for all 20 groups; normalized inference diagnostics matched, label hook matched, and three true-leave scores repeated exactly per state |
| Compute gate | **17/20** groups feasible; requirement 16/20 |
| Mean game-group LiftBits | **+0.0191 bits** |
| 95% game-cluster bootstrap interval | **[-0.1556, +0.2001]** |
| Predictive gate | **Not passed**; lower endpoint was not above zero |

The estimate is near zero and imprecise. It neither confirms predictive benefit nor establishes harm. Do not rescore these opened labels or tune budget/temperature on them.

## Method and artifacts

M608's original full move/search parity requirement was not changed retroactively. M611 preregistered inference-specific parity before collection because M609/M610 found stable inference diagnostics and true-leave scores alongside deadline-sensitive move/search output. All three label-blind calls were frozen before scoring labels. The game-level statistic averages the three labelled LiftBits values, then resamples game groups 20,000 times with seed 611.

- Preregistration and collection correction: `M-611_budget2_inference_predictive_confirmation_preregistration.md`, `M-611_collection_correction_amendment.md`
- Collection: `M-611_retry1_collection_freeze.json`, `M-611_retry1_integrity_audit.json`, raw panel/turn stream under `experiments/bench-external/`
- Fixtures and phases: `M-611_retry1_fixtures/`, prediction/scoring freezes, raw rows, and `M-611_retry1_results.json`
- Runners: `mitsake/scripts/m611_*`
- Family: **Belief state, rack inference, and hidden-information modeling** (primary; no secondary family). This is the second consecutive substantive experiment in this family after M608. M609/M610 are protocol diagnostics and do not advance/reset the family streak.

No default, champion, or promotion state changed. Next hypothesis must use a different primary family under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`.

