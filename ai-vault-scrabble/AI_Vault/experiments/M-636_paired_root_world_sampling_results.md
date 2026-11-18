# M636 result: pilot-adaptive paired root-world sampling

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning. **Disposition:** registered synthetic mechanism gates pass; no Scrabble-strength evidence.

## Frozen procedure and implementation correction

M636 compared 12 bounded action-value arms at a fixed 64 observations per arm. Control used independent worlds per arm. Treatment used eight shared pilot worlds, selected pilot leader/runner-up by sample mean (lowest-index tie break), and continued with shared worlds only when their unbiased sample covariance was positive. Both policies then used the same argmax-of-means decision rule. Three known-covariance regimes and three best/runner-up gaps were evaluated with 100,000 Monte Carlo replicates per cell.

The first frozen runner had a cell-key/metric-key variable collision. It was stopped when progress output exposed the defect, before any raw file or result summary was written or examined. Its seeds 6360001-6360009 are retired. The correction amendment records the failure and authorizes one fresh block under the unchanged design. Retry1 used seeds 6360010-6360018; corrected aggregation passed a pre-freeze smoke. The failed first block is not combined with or reused by retry1.

## Results

Primary values are treatment minus control mean simple regret; negative favors treatment. Intervals are the preregistered paired 99% Monte Carlo intervals.

| Covariance regime | Gap | Control regret | Treatment regret | Delta (99% interval) | Regret reduction | Treatment paired worlds | Estimator-difference variance, control → treatment |
|---|---:|---:|---:|---:|---:|---:|---:|
| Positive | 0.25 | 0.33040 | 0.13079 | -0.19961 [-0.20593, -0.19329] | 60.42% | 99.41% | 6.5602 → 2.0247 |
| Positive | 0.50 | 0.41462 | 0.18910 | -0.22552 [-0.23228, -0.21876] | 54.39% | 99.35% | 6.5342 → 2.0237 |
| Positive | 1.00 | 0.52423 | 0.22935 | -0.29488 [-0.30281, -0.28695] | 56.25% | 99.40% | 6.5557 → 2.0184 |
| Zero | 0.25 | 0.12989 | 0.13171 | +0.00182 [-0.00149, +0.00513] | -1.40% | 42.95% | 2.0113 → 1.9785 |
| Zero | 0.50 | 0.18762 | 0.18896 | +0.00135 [-0.00251, +0.00520] | -0.72% | 42.62% | 1.9931 → 1.9863 |
| Zero | 1.00 | 0.22716 | 0.22641 | -0.00075 [-0.00601, +0.00451] | 0.33% | 42.40% | 1.9867 → 1.9924 |
| Adverse | 0.25 | 0.33082 | 0.22653 | -0.10430 [-0.11154, -0.09706] | 31.53% | 39.94% | 6.4812 → 8.7511 |
| Adverse | 0.50 | 0.41336 | 0.31202 | -0.10134 [-0.10891, -0.09377] | 24.52% | 39.59% | 6.4952 → 8.6122 |
| Adverse | 1.00 | 0.52128 | 0.44604 | -0.07524 [-0.08412, -0.06636] | 14.43% | 39.98% | 6.4884 → 8.6676 |

Both preregistered gates passed. Positive-covariance treatment regret fell by at least 10% in all three gaps, and all three paired 99% intervals were below zero. In every zero/adverse cell, the upper interval endpoint for regret increase was below +0.05 utility points.

## Interpretation and anomaly

The mechanism is strong in this synthetic model when a shared factor makes root values positively correlated: paired worlds remove much of that shared noise from action comparisons. The pilot selected shared sampling about 99.4% of the time in that regime. In the zero regime, it selected pairing about 42.7% of the time, but the expected regret difference remained near zero, as the registered marginal distributions imply.

An unpredicted result occurred in the adverse regime. The treatment lowered simple regret by 14.43-31.53%, even though the estimated variance of the true best-versus-runner-up mean difference rose from about 6.49 to 8.61-8.75. The pilot only inspects the provisional leader pair; once it chooses shared sampling, all 12 arms are coupled. Positive covariance among the many lower-ranked arms can reduce their competition against the best move even while the best/runner-up pair's variance worsens. This is a plausible explanation, not a confirmed causal decomposition. Preserve it as a follow-up question; do not interpret the adverse-regime gain as evidence that negative covariance is harmless in real Scrabble.

A frozen-raw descriptive breakdown supports that explanation. In the adverse regime, treatment more often selected the true runner-up (45.00% vs 40.45% at gap 0.25; 41.53% vs 37.74% at gap 0.50; 35.55% vs 31.24% at gap 1.00), but selected a lower-ranked arm less often (4.76% vs 9.29%; 3.94% vs 8.26%; 2.89% vs 6.49%). This is post-analysis diagnosis, not a preregistered endpoint; counts are recoverable from the saved regret values and known arm means. Full per-arm counts are in `M-636_retry1_error_source_diagnostic.json`.

The experiment supports only a mechanism in the registered bounded factor model. Its common factor is an abstract shared hidden world, not a legal Scrabble rack/draw simulation. It does not establish that root returns in Mitsake have positive covariance, that such worlds can be coupled without changing marginals, that a Rust implementation is cheaper, or that move choice/game strength improves. The next step is a diagnostic on fresh legal public states that measures real root-return covariance and audits the exact shared-rack/draw coupling before any production-search implementation.

## Integrity, artifacts, and reproduction

- Initial freeze: `M-636_implementation_freeze.json`; failed runner block 6360001-6360009 retired without outcome analysis.
- Correction amendment: `M-636_runner_correction_amendment.md`.
- Retry1 freeze: `M-636_retry1_implementation_freeze.json`, SHA-256 `91cf1f570a6b4cfb19dfbbd5376583f069d37a74cd012ae38a1146335d5453ff`.
- Raw replicate summaries: `M-636_retry1_paired_world_raw.npz`, SHA-256 `9f1ef0835541a54b98a903c5f51a7192c5a4f160f1bef38bf9af7b0395b63f46`.
- Independent analysis: `M-636_retry1_paired_world_analysis.json`, SHA-256 `6670e1f032c0c0089d0ded908c7712fa61ce230f8d68806459bd3b60a5ac0b6b`.
- Integrity audit: `M-636_retry1_integrity_audit.json` (9/9 checks pass).
- Exploratory error-source breakdown: `M-636_retry1_error_source_diagnostic.json`; no gate or seed selection used it.
- Simulator and analyzer: `mitsake/scripts/m636_paired_world_sim.py`, `mitsake/scripts/m636_analyze_paired_world.py`.
- Runtime: repository venv Python 3.13.14, NumPy 2.5.2. Retry1 completed nine cells/900,000 replicates in 35.24 seconds.

Reproduce from repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m636_paired_world_sim.py run
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m636_analyze_paired_world.py
```

Do not rerun either seed block. No production code, default, champion, benchmark, EX-182 result, or Macondo seed changed. Compute-allocation family streak is 1; no promotion inference.
