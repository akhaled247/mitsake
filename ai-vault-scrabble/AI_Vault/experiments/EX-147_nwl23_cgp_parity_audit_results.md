# EX-147 — NWL23 static CGP parity audit results

**Run:** 2026-10-18 (session 71)  
**git:** `ce2e9cc`  
**Artifact:** `bench-external/EX-147_cgp_parity_audit.json`

## Summary

| Metric | Value |
| --- | --- |
| Positions | 8 (2 loss seeds × 4 search turns) |
| Pass rate | **1.000** (with equity-tie rule; strict placement match **0.875**) |
| Errors | 0 |
| Move-count failures | 0 |
| Strict top-placement mismatches | 1 (equal equity **0.0** delta, score 86) |

**Gate:** **PASS** per prereg (≥ 0.90 pass rate, ≤ 2 count failures, 0 errors).

## Exemplar

Seed `20262987` turn 0: our top `E7 XAntHOMA` vs Macondo gen #1 `E1 XAntHOM.` — same equity and score; tie-break differs (cf. identical value, multiple optima in MDP terminology).

## Mechanism

L1 static layer is **not** the binding rung-12 gap; proceed to L3 court EX-148 (depth-2, no equity floor).
