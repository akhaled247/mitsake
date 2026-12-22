# M1281 closeout: local afterstate teacher

**Disposition: CLOSE / NO ROOT VALUE ADVANCE.** A fixed CPU ridge predictor trained on 6,695 reconstructed play afterstates improved cross-fitted action-target MSE from the fold-mean baseline **0.2486 to 0.1201** across eight held-out source clusters. It switched the frozen equity root on only **2/8** held-out views. On the paired M1279 depth1-search terminal worlds, the root-choice match-point delta was **0.000**, hierarchical cluster/world bootstrap 95% CI **[-0.0586,+0.0547]**. Mean spread delta was +2.21, descriptive only; the registered positive WDL mean and positive lower-bound gate failed.

All 512 depth1-search games (two roots × 32 worlds × eight clusters) were reconstructed. Every action was legal, move scores matched, and terminal spread matched the M1279 record. Independent audit reproduced the sample totals, root/world pairing, match-point mean and interval, and spread mean. No hidden opponent rack, future draw, terminal label, or outcome-derived field entered the 316-feature vectors.

The held-out prediction loss improvement did not transfer to stronger root choices. Given two root switches and eight independent source clusters, this is a local feasibility result, not independent confirmation or a strength claim. Do not integrate or tune this model on M1279. No engine defaults changed.

Artifacts: `M1281_local_afterstate_teacher_preregistration.md`, compressed features `M1281_local_afterstate_teacher.jsonl.gz`, result `M1281_local_afterstate_teacher_result.json`, audit `M1281_local_afterstate_teacher_audit.json`, and runners `mitsake/scripts/m1281_local_afterstate_teacher.py` / `_audit.py`.
