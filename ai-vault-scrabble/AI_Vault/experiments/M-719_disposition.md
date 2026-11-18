# M719 disposition: root-normalized pairwise action ranking

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value or policy models (family streak 1). **Outcome:** stopped at the seed-free fixture feasibility gate; ranking hypothesis unadjudicated.

## What completed

- The pairwise ranker is frozen from 40 M714 development roots only, using 480 actions and 66 soft-label pairs/root. Model SHA-256: `864b87991c938241807b07d3bd42629c380ca930e968ad7c4ab5e3595d677d35`.
- `mitsake/.venv/Scripts/python.exe -m pytest tests/test_m719_pairwise_ranker.py -q`: **4 passed**.
- `mitsake/.venv/Scripts/python.exe scripts/m719_tier1.py`: **PASS**, SHA-256 `bff249d6babadec31bec23475cc7ebd055b7672f3bbba4cfec57f295a5fd880b`. It verified 40 development roots, 12 actions/root, root-total pair weight 1, per-root target-offset invariance, and exact model reproduction. No M714 heldout input was accessed.

## Feasibility stop

The preregistered seed-free eligible-root probe used fixed fixture seed **7190001**. Its Random-vs-Greedy trajectory had no root satisfying the registered 12-40 legal-action range at turns 8-40, so the probe stopped before any action-value calls. The preregistered rule requires retiring an ineligible fixture without replacement. Retire 7190001; do not choose another seed under this registration. No target roots, values, regrets, runtime estimate, source-seed reservation, or competitive result were produced.

The pairwise-ranking hypothesis remains untested. This is a fixture feasibility failure, not evidence for or against the ranker. The frozen M714 development data remain training-only; the M714 heldout values and M716-M719 diagnostic outputs were not accessed as training labels. No production/default/champion/EX-182 changes.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m719_pairwise_ranker.py -q
.\.venv\Scripts\python.exe scripts/m719_tier1.py
.\.venv\Scripts\python.exe scripts/m719_runtime_probe.py
```

The model training and fixture probe are one-shot artifact writers. The model freeze and Tier 1 report already exist; the probe's fixed fixture is retired and must not be rerun unchanged.

## Reusable work

Keep `m719_pairwise_ranker.py`, its tests, the M714 development-only model freeze, and Tier 1 validation as reusable research artifacts. Any reuse for target evaluation needs a new preregistration and fresh deterministic fixture selection rule; no M719 source seeds were reserved.
