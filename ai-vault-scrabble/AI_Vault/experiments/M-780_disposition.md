# M780 disposition: empirical win probability transfer

**Status:** valid development comparison; strength result inconclusive and both strength gates failed. No confirmation, promotion, or default change.

## Integrity and frozen result

All 28/28 paired clusters (112 games) passed integrity. The frozen source set and native binary were verified; the collection completed under the preregistered protocol, and `m780_aggregate.py` was run exactly once. The immutable summary is `M-780_aggregate.json`. Do not rerun the aggregator or reopen this panel as a tuning set.

Treatment changed only `depth2_objective` from `spread` to empirical W/D/L ranking of completed rollout returns. Both arms used the M752 12-candidate, 8-trial parallel package, 16 Mitsake workers, and pinned Macondo v0.13.9 SIMMING at 16 threads.

## Results

- Paired treatment-minus-control spread: **+5.41 points/game**, 95% paired t interval **[-18.67, +29.49]**, n=28. The preregistered +8 mean/lower-bound gate failed; the interval also does not reject the hypothesis. This is inconclusive evidence, not a supported gain.
- Control absolute mean spread: **-26.05**, 95% CI **[-49.75, -2.36]**.
- Treatment absolute mean spread: **-20.64**, 95% CI **[-43.87, +2.59]**; W/D/L **17-0-39**. The absolute strength gate (mean at least +10, lower bound above zero) failed.
- Treatment/Macondo decision-wall geometric ratio: **0.03199 raw**, **0.03201 adjusted**; both frozen one-sided log-ratio bounds passed. Process-CPU ratio was **0.01131**. This is a large wall-time advantage under an unequal-compute comparison, not compute-matched superiority.
- Within Mitsake, treatment used about **7.3% more search wall** and **6.5% more CPU** per cluster than spread ranking, based on the paired arm summaries. The objective change therefore did not demonstrate a strength-per-compute improvement.

## Interpretation and next experiment

The result does not establish that empirical win probability is ineffective: the paired interval is wide and spans meaningful harm and benefit. It does show that this implementation did not clear the preregistered development gate, did not improve W/D/L count, and cost more than the control. Do not repeat the same objective transfer or tune on these seeds. The M752 package remains opt-in; champion and production defaults remain unchanged.

The owner-directed integration mission now takes precedence over another root-objective comparison. Next, build a development-only strength-versus-total-thinking-time curve for the existing M752 package against pinned Macondo, varying Mitsake's decision budget on disjoint development clusters. Freeze the candidate budget selection rule and a fresh independent confirmation before any confirmatory games. Keep per-game wall and whole-tree CPU separate; same worker count is not a compute match. If no budget demonstrates supported competitive strength, return to the ranked source gap matrix for an integration that directly addresses the observed search/decision deficit. Do not use retired or exposed M780 seeds.

## Reproduction and provenance

Collection: from repository root, `& .\\mitsake\\.venv\\Scripts\\python.exe .\\mitsake\\scripts\\m780_run_all.py --execute` (historical; do not rerun). The frozen aggregate was produced once with `& .\\mitsake\\.venv\\Scripts\\python.exe .\\mitsake\\scripts\\m780_aggregate.py` (historical; do not rerun). See the preregistration, source freeze, seed reservation, collection progress, raw data, startup logs, and aggregate in this directory. Seeds **20297392-20297419** are consumed and retired; next fresh official seed is **20297420**.
