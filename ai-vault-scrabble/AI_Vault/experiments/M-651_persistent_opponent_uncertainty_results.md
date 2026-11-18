# M651 persistent opponent-model uncertainty: results

**Date:** 2026-11-15. **Status:** deterministic fixture gate passed; no Scrabble-state or strength evidence.

## Exact mechanism result

The frozen disagreement matrix was `((10, 0), (4, 4))` with equal model weights. Hand calculation and implementation agree:

- Posterior-predictive scores are `(5, 4)`; select row 0.
- Worst-case scores are `(0, 4)`; select row 1.

The frozen control matrix was `((8, 6), (5, 5))`. Both formulations select row 0 (posterior-predictive `(7, 5)`; worst-case `(6, 5)`). Input validation also rejects malformed tables, nonfinite values, negative/all-zero weights, and unknown criteria. The focused suite passed **8/8** both before and after source/test hashing.

## Interpretation and limitation

This verifies only that the two preregistered risk criteria behave as their formulas specify and that the fixture exercises one disagreement and one agreement. It does not establish which criterion is appropriate for Scrabble, whether the model support/prior is calibrated, whether the helper improves root decisions, or whether playing strength changes. The helper is isolated and not connected to SearchAgent or defaults. No seeds or external data were used.

## Protocol note

The first focused run happened after implementation but before a source/test hash freeze. This sequencing deviation is retained, not erased. Inputs were then hashed, and the same focused suite was rerun against the frozen hashes; that rerun confirms reproducibility of this deterministic fixture, not independent empirical confirmation. No thresholds, matrices, or implementation were changed between runs.

## Reproduction

From `mitsake/`, run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_opponent_model_choice.py -q
```

The source/test hashes and preregistration are in `M-651_source_test_freeze.json` and `M-651_persistent_opponent_uncertainty_preregistration.md`.
