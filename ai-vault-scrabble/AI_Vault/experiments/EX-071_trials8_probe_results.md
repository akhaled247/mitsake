# EX-071 — SC-RUN probe (trials=8 vs 4)

**Disposition:** **RUNTIME_GATE_PASS** — continue to prefix per prereg.

| Metric | Value |
| --- | --- |
| Paired mean Δspread | **+44.0** (95% CI −44.9 to 132.9; n=4) |
| Control vs heuristic mean | −86.0 |
| Treatment vs heuristic mean | −42.0 |
| Probe wall | 39.5 s |
| Point 40-game est. | 377.8 s |
| Conservative est. (CV=1.098) | **792.5 s** ≤ 1200 s |
| Backend | native (rust) |

Artifact: `EX-071_trials8_probe_20262131_4games.json`

**Note:** Probe spreads are high-variance; gate is timing-only.
