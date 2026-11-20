# M749 disposition: small synthetic gains, advancement gate missed

**Date:** 2026-11-20. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1). **Outcome:** integrity passed; registered practical improvement gate failed. No Scrabble or playing-strength evidence.

## Results

The frozen 240-case suite completed in 0.090 seconds; maximum observed RSS was 44,806,144 bytes. Every treatment and control used exactly 192 action/world evaluations per case. The registered stage schedule was 12/6/3/2 active actions with 4/8/16/24 new common worlds per stage. Source hashes matched the pre-suite freeze.

| Stratum | Sequential-halving regret | Uniform regret | Paired delta | 95% paired case-bootstrap interval | Advancement |
|---|---:|---:|---:|---:|---|
| Correlated Gaussian | 0.00432 | 0.01743 | -0.01311 | [-0.02573, -0.00205] | Direction favors treatment; -0.05 practical threshold missed |
| Heteroscedastic Gaussian | 0.02744 | 0.06687 | -0.03942 | [-0.09591, -0.00175] | Direction favors treatment; -0.05 threshold missed |
| Rare catastrophe | 0.13036 | 0.16137 | -0.03102 | [-0.10076, +0.05605] | No registered harm signal |

Sequential halving had lower regret in 8/80 correlated cases and 10/80 heteroscedastic cases, with 69 and 66 ties respectively; it was worse in 3 and 4 cases. Under rare catastrophes it was better in 16, tied in 58, and worse in 6. The paired intervals exclude zero in the first two strata, but the estimated gains are smaller than the preregistered practical effect threshold. Advancement therefore fails. High tie counts show that the synthetic setup often left the selected move unchanged.

## Interpretation

The registered ordinary sequential-halving allocation has a small favorable direction in these synthetic distributions, especially the heteroscedastic stratum, but it did not meet the advancement magnitude gate. Preserve this as a modest mechanism signal, not a verified Scrabble improvement. Do not retune the 240 cases or relax the threshold. M746's world-medoid sampler and M749's root-action elimination are distinct mechanisms; neither result validates the other.

All cases are consumed and retired. No M748 root, values, rack worlds, Macondo seeds, or match data were reused. No new roots or seeds were consumed.

## Artifacts and continuation

- Preregistration: M-749_paired_sequential_halving_preregistration.md.
- Source freeze: M-749_implementation_freeze.json.
- Seed-free Tier 1: M-749_tier1_validation.json (3 focused tests passed).
- Suite result: M-749_tier1_results.json; integrity audit: M-749_postrun_integrity_audit.json.
- Reproduction command (suite consumed; do not rerun): from mitsake/, .venv/Scripts/python.exe -m scripts.m749_run_suite.

No champion, production default, EX-182 court, benchmark, or ladder state changed. Compute-family streak is 1. M750 must be selected from a fresh slate with candidates from at least three distinct families.
