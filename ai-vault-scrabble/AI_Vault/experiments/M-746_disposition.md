# M746 disposition: cost-space world compression missed advancement

**Date:** 2026-11-20. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1). **Outcome:** all synthetic cases completed with integrity; registered regret thresholds failed. No Scrabble feasibility or strength evidence.

## Registered results

All 240 frozen matrices completed (80 each Smooth, Mixed, Rare-catastrophe) in 0.556 seconds total. The 5 focused seed-free fixtures passed after amendment01. The first suite launch failed before `main()` due to direct-script import path; amendment02 changed only the entrypoint and no case was generated. The corrected frozen module invocation ran the suite exactly once. Maximum observed RSS was 48,693,248 bytes.

| Stratum | Treatment mean regret | Uniform mean regret | Treatment minus control | Paired case bootstrap 95% CI | Gate |
|---|---:|---:|---:|---:|---|
| Smooth | 0.0780 | 0.1061 | -0.0281 | [-0.0532, -0.0037] | Direction supported, practical threshold -0.25 missed |
| Mixed | 0.1423 | 0.1252 | +0.0171 | [-0.0099, +0.0452] | No supported improvement; advancement missed |
| Rare catastrophe | 0.1181 | 0.1094 | +0.0087 | [-0.0229, +0.0399] | Registered harm gate not met |

The smooth result shows a small benefit when proxy values closely track exact payoffs; it is far below the registered magnitude threshold. The mixed stratum does not establish benefit. The rare-tail guard did not trigger. Therefore the joint Smooth/Mixed advancement gate failed, and M746 does not authorize a Scrabble-root study under this hypothesis.

The treatment used 16 weighted farthest-first medoids; control used 16 uniformly sampled worlds. Both used 192 exact payoff accesses per case. Mean reported work was 1,536 proxy operations and 221,184 distance operations per root. Median synthetic case runtime ranged from 1.815 to 1.962 ms by stratum. These synthetic timings do not establish native Scrabble runtime savings.

## Interpretation and limitations

The tested policy-driven representative-world sampler does not meet the preregistered practical regret reduction in both proxy-noise regimes. This is evidence against this farthest-first L1 medoid design under the registered synthetic distributions, not a general disproof of decision-aware scenario reduction. The smooth-stratum interval is negative but its effect is small; mixed proxy noise removes the signal. Possible next directions include a cheap proxy better calibrated to deep Scrabble continuation values, scenario selection focused on action ranking rather than value-vector distance, or a separately justified alternate distance/weighting mechanism. Do not tune K, distance, noise strata, or selection rules on this closed suite.

All 240 cases are consumed and retired. No game state, hidden rack, Macondo seed, source cohort, or production configuration was used. The current champion/defaults and EX-182 remain unchanged. Compute-family streak is 1. Next choose from a fresh, diverse slate; do not route back into Search immediately if another same-family experiment is conducted.

## Protocol record and artifacts

- Selection: `M-746_post_disposition_three_family_slate.md`
- Preregistration: `M-746_cost_space_world_compression_preregistration.md`
- Corrections: `M-746_preregistration_amendment01_tier1_assertion.md`, `M-746_preregistration_amendment02_runner_entrypoint.md`
- Source freezes: `M-746_implementation_freeze.json` (superseded), `M-746_implementation_freeze_v2.json` (superseded), `M-746_implementation_freeze_v3.json` (executed)
- Tier 1 raw rows and summary: `M-746_tier1_results.json`
- Reproduction: from `mitsake/`, `.venv/Scripts/python.exe -m pytest tests/test_m746_scenario_compression.py -q`, then `.venv/Scripts/python.exe -m scripts.m746_run_tier1` (suite is consumed; do not rerun).
