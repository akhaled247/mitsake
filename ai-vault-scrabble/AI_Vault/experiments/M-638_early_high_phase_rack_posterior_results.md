# M638 results: early high-phase rack posterior

**Disposition: predictive gate passed; no playing-strength claim.** Primary family: Belief state, rack inference, and hidden-information modeling. This follows M637's two-experiment Compute-allocation streak and starts a new family streak at 1.

## Frozen procedure and integrity

- Macondo v0.13.9 `SIMMING_BOT`, NWL23, seeds 20270923-20270962; 40/40 games reached the frozen 16-ply cap without helper failure. Collection took 760.01 seconds.
- The helper context remained 12 seconds, one thread, pinned master seed and ONNX runtime. No replacements or retries were used.
- The label-blind replay passed public-state transitions for all 640 turn rows and selected 39 first-eligible high-phase states from 39 distinct game groups. The one omitted game had no eligible state.
- T3 and T6 predictions used the same 64-particle proposal seed, 64-sized batch, and 500 ms inference cap. The public prediction file was frozen before scoring; prediction SHA-256: `a144efabad8982dfcccecd18fd5cbe1b1a02ad0ce4cfedcdb135daf0df7ee707`.
- The separate scorer verified the actual Macondo rack label against deterministic rack replay on every opponent turn and passed all public pre/post-state checks. No search-side rack entered the prediction or selection pipeline.

## Registered endpoints

T6 minus T3 normalized 27-type rack-composition Brier, equal-weighted over selected games:

- Mean difference: **-0.00023637**.
- 95% game-cluster bootstrap CI: **[-0.00034647, -0.00013222]**; upper endpoint is below the registered -0.00001 threshold.
- Posterior update completion: T3 **94.87%**, T6 **92.31%**, both above 75%.
- T6 minus uniform mean Brier: **+0.00002111**, inside the +0.00010 guardrail.
- All registered predictive, compute-feasibility, uniform-guardrail, and integrity gates passed.

The result supports a small early high-phase predictive benefit for T6 over T3 on this frozen NWL23/Macondo cohort. It does not establish better move selection or playing strength, and says nothing about low-bag phases, stream-mode integration, production defaults, champion status, or EX-182 advancement. Truncated 16-ply games are diagnostic trajectories, not terminal match outcomes.

## Artifacts and reproduction

- Preregistration: `M-638_early_high_phase_rack_posterior_preregistration.md`
- Implementation/runtime freeze: `M-638_implementation_freeze.json` (29 frozen inputs)
- Collector and raw panel: `mitsake/scripts/m638_collect.py`, `bench-external/M-638_macondo_simming_20270923_40games.json`, corresponding `.log` and `_turns.jsonl`
- Label-blind predictor and freeze: `mitsake/scripts/m638_predict.py`, `M-638_label_blind_predictions.json`, `M-638_prediction_freeze.json`
- Scorer/results: `mitsake/scripts/m638_score.py`, `M-638_early_high_phase_rack_posterior_results.json`
- Collection command: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m638_collect.py`
- Label-blind command: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m638_predict.py`
- Scoring command (opens rack labels only after the prediction hash check): `mitsake/.venv/Scripts/python.exe mitsake/scripts/m638_score.py`

The registered seed block is spent and retired. Next fresh Macondo seed: 20270963. No production or champion files were changed.
