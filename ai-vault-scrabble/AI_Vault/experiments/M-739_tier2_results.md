# M739 Tier 1/2: seed-free conditional-logit feasibility

**Date:** 2026-11-19. **Primary family:** Opponent action or reply policy (streak 1). **Scope:** algorithmic/synthetic feasibility only. **Status:** PASS. No Macondo or historical turn data were read; no seeds were reserved or invoked.

## Preregistered implementation

The frozen protocol is `M-739_cross_fitted_conditional_reply_preregistration.md`, clarified before implementation by amendment 01. A six-feature conditional logit accepts only per-action feature rows at prediction time; it has no board/rack/game/profile metadata interface. Features separate immediate score, leave value, premium exposure, tiles used/bingo, and score-by-bag-phase interaction. Real-data fitting is preregistered with L2 0.01, deterministic float64 Newton steps, and complete-game cross-fitting. The current feature/model implementation is experimental and has not been integrated into Mitsake's production search.

## Correctness and synthetic gates

Focused tests: **8 passed**. They cover finite normalized probabilities, permutation equivariance, stable softmax, equal-feature ties, deterministic fitting, exact conditional-logit recovery, finite-sample heldout likelihood against a uniform null, legal NWL23 opening move generation/unique action identity, six-feature finiteness, and rejection of nonfinite values or metadata-shaped inputs.

The independent runner `scripts/m739_tier2_synthetic.py` passed all frozen gates:

| Check | Result | Gate |
|---|---:|---:|
| Exact expected-likelihood oracle, 240 choice sets | converged in 6 iterations | required |
| Max error on heldout generating probabilities | 1.39e-16 | <=1e-6 |
| Sampled-label heldout mean log likelihood | -1.4166 | must exceed null |
| Uniform null mean log likelihood | -2.5840 | — |
| Runtime at 10,000 action rows | 0.178 s | <=5 s |
| Overall Tier 2 | PASS | all registered gates |

Machine-readable evidence is `M-739_tier2_synthetic_results.json`; it records deterministic PRNG identifiers, code hashes, and the no-Macondo-data boundary. Reproduce from `mitsake/` with:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m739_conditional_reply.py -q
.\.venv\Scripts\python.exe scripts/m739_tier2_synthetic.py
```

## Interpretation and next gate

This establishes that the optimizer recovers its synthetic conditional distribution and runs cheaply at the tested scale. The heldout synthetic result is generated-data sanity, not evidence that Macondo choices follow this model, improve reply decisions, or increase spread. It does not falsify or confirm the behavioral hypothesis.

Next implement the fresh-data collector/scorer with complete-game fold boundaries, action replay and leakage checks, fitted-per-profile fixed-temperature controls, and stratified game-bootstrap analysis. Add fault-injection/persistence coverage, audit all inputs and unused seed proposals, freeze hashes, and only then reserve a fresh development cohort. Confirmation collection is conditional on the frozen development gate. Champion/defaults and official promotion requirements remain unchanged.
