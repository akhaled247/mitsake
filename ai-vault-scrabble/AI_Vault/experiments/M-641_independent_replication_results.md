# M641 independent replication result

**Date:** 2026-11-15. **Primary family:** Data, opponent characterization, empirical behavioral models (family streak 2). **Disposition:** fixed-gamma action-prediction replication passed; no strategy or strength inference.

## Frozen procedure and integrity

The development-selected M640 coefficient **gamma=1.25** was held fixed against the gamma=1.0 equity-softmax baseline, with temperature 6. The independent cohort used fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` seeds **20271063-20271142**, 80 games at the preregistered 16-ply cap and 12-second helper context. Collection completed in **1,437.28 seconds**, with all 80 games reaching the cap and no helper failures.

Replay passed for **1,280 turn rows**. It uniquely reconstructed 587 eligible high-bag legal choices from 80 distinct game groups; 53 exchanges were validated and excluded. Tile/rack conservation and the NWL23 KLv2 identity `equity = score + leave_value` passed. No search-rack leakage was present.

## Registered result

| Measure | Result | Gate |
|---|---:|---:|
| Fixed gamma | 1.25 | preregistered from M640 |
| Eligible choices / game groups | 587 / 80 | >=100 / >=15 |
| Candidate minus gamma=1.0 log likelihood | **+0.02613 nats/play** | >= +0.02 |
| 95% game-cluster bootstrap interval | **[+0.00133, +0.05306]** | lower endpoint > 0 |

All support, point-mean, lower-bound, and integrity gates passed. M641 independently replicates improved Macondo action prediction for this high-bag NWL23 population. Do not pool M640 and M641 to create a larger claim, refit gamma on M641, or describe the result as improved rack inference or playing strength. No search integration, default/champion/EX-182 change, or promotion follows.

## Artifacts and reproduction

- Slate and preregistration: `M-641_post_M640_research_slate.md`, `M-641_leave_value_replication_preregistration.md`.
- Freeze: `M-641_replication_freeze.json`, SHA-256 `3cff2fe2f229fa913e04ed4fa8e3d0e8e76f8f6f1e2f9a9c2b80c6f06e25f24d`.
- Collection manifest: `M-641_replication_collection_manifest.json`, SHA-256 `c0792223ce650ab376844992c9865084df8aecbad1d9de19abd8fa47a3daf8c3`.
- Analysis: `M-641_replication_analysis.json`, SHA-256 `1ed6d252cabd94d914ed7cd70db9bc8523e17ec0066bf99d2341d9246adfd523` (contains the fixed seed list, gate outcomes, integrity summary, and source hashes).
- Panel: `bench-external/M-641_replication_20271063_80games.json`, SHA-256 `c978b74baeba908b789415bbddf06d203e21b9af946dd5e4914126dd04217330`.
- Turn stream: `bench-external/M-641_replication_20271063_80games_turns.jsonl`, SHA-256 `a81f4b98f18700bb75bac6c5f50c420cee8f98108d747160665bec6a715decd5`.
- Collector log: `bench-external/M-641_replication_20271063_80games.log`, SHA-256 `c958ceaa49750676bb839e84fe05125fc440c771490b40b503e43d42c4945925`.
- Dedicated scripts: `mitsake/scripts/m641_freeze.py`, `m641_collect.py`, `m641_score.py`; all were syntax-compiled before freezing.
- Reproduce only from the archived frozen artifact; do not recollect seeds 20271063-20271142.

All M641 seeds are spent and retired. Next fresh Macondo seed: **20271143**. Since M640 and M641 are consecutive Data-family experiments, the next substantive experiment must use another family.
