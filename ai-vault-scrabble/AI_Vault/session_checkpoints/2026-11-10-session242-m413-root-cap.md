# Session 242 checkpoint — M-413 incomplete at the root cap

## M-412 research state

M-412's paired KG primary gate failed adversely on its reused 30-root diagnostic: PKG minus paired-sequential regret +1.456, game-cluster bootstrap 95% [+0.279,+2.645]. A post hoc exact-world replay reproduced all holdout means and found mean cross-challenger difference correlation +0.504 and paired-to-independent variance ratio 0.473. This makes dependence a plausible misspecification, but is not causal or strength evidence. Keep the M-412 primary result unchanged.

## M-413 result

M-413 preregistered an independent-per-challenger warm start for KG and compared it with common-start KG, paired sequential, paired uniform, and independent uniform on a fresh ten-game Macondo v0.13.8 `macondo-simming` cohort, seeds 20267135–20267144. M310 passed all 10 games, with 116 unseen-tile checks, no exclusions, and no privacy violations. All 30 root identities were frozen at 12 candidates/root.

Six roots completed. Each had five methods × exactly 96 discovery evaluations and 128 holdout worlds; maximum completed root time was 103.50s. Root 6 completed its five discovery arms (480 calls) but exceeded the registered 180s root deadline during holdout candidate scoring. Its incomplete holdout vector was not flushed and its length is unknown. No final result or primary statistic exists. The evaluator's error string incorrectly refers to its inherited 240s cap; M413 supplied the registered 180s deadline. The partial progress journal records the failure. Retire the entire seed block; do not retry, substitute, or infer from the six roots.

Disposition: this is an incomplete feasibility failure, not evidence for or against independent-start KG. The algorithm comparison cannot pass its 30-root gate.

## Artifacts

- Preregistration, implementation freeze, and frozen roots: `experiments/M-413_independent_stream_knowledge_gradient_preregistration.md`, `M-413_implementation_freeze.json`, `M-413_analysis_freeze.json`
- Observation and M310: `bench-external/M-413_observation_20267135_10games.json`, `traces/M-413_observation_20267135.jsonl`, `M-310_live_data_audit_20267135_M413.json`
- Failure report/summary/manifest and partial journal: `M-413_incomplete_root_cap_results.md`, `M-413_incomplete_results.json`, `M-413_analysis_manifest.json`, and `M-413_independent_stream_knowledge_gradient_results.json.progress.jsonl`
- Runner: `mitsake/scripts/m413_independent_stream_knowledge_gradient.py`

## Continuation

M-414 should use new seeds beginning at 20267145 and a preregistered 240s/root limit, matching the established M386 per-root cap. This is a new cohort because M413's roots and six completed evaluations are spent. Keep the exact 30-root phase selection, five methods, 96 calls/method, 128 holdout worlds, M310 integrity, per-world vector retention, and cluster-by-game bootstrap. Do not raise caps or alter decision rules after M414 measurement starts. No strength claim, champion/default change, or EX-182 change is authorized.
