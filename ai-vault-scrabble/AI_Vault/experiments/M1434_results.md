# M1434 — independent reply-threat validation

**Independent validation passed all M1433 predictor thresholds.** M1350 was an audited 64-game Macondo v1.0.8 cohort with 32 pairing clusters; its keys were disjoint from M1372. Using all 131 eligible Search→Macondo pairs and the frozen 64-world estimator, AUC for an actual reply score >=50 was **0.952** (95% cluster bootstrap CI **[0.916,0.985]**). Brier improvement over leave-one-cluster-out prevalence was **+0.0331** (CI **[+0.0083,+0.0594]**). Thirteen replies met the threshold.

This validates prediction of a high-scoring reply opportunity on one independent panel. It does not establish that changing Mitsake's move to reduce that probability improves game results. Next, screen a reply-threat-aware action selector under paired terminal outcomes, preserving static equity support and measuring actual clock cost. No strength claim or default change.

Evidence: `M1434_results.json`, preregistration, runner `mitsake/scripts/m1434_reply_threat_external_holdout.py`.
