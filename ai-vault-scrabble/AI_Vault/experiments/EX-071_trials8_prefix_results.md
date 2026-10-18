# EX-071 — Prefix 10 games (trials=8 vs 4)

**Disposition:** **NO_ADOPT** — SC-INT reject; prefix gate fail; **no main** per prereg.

| Metric | Value |
| --- | --- |
| Paired mean Δspread | **−37.7** (95% CI −106.0 to 30.6) |
| Control vs heuristic mean | −35.3 |
| Treatment vs heuristic mean | −73.0 |
| Prefix gate (+5.0) | **FAIL** |
| Wall | 76.0 s |

Artifact: `EX-071_trials8_prefix_20262131_10games.json`

## Interpretation (cross-discipline)

More MC samples reduced variance of the **same biased** one-ply legacy estimator but moved selected moves toward a different local policy; on this held-out block, that hurt spread vs heuristic (cf. investing compute in a misspecified value function—standard bias–variance: variance ↓, bias unchanged). Macondo EX-068 showed trials=8 could help vs **stochastic** external bot but not here vs deterministic heuristic.

**Next lane:** EX-072 depth-2 single-knob (E-9+), not default trials=8.
