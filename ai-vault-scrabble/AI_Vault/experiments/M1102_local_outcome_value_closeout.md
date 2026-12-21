# M1102 closeout — direct local outcome value learning

**Decision: no integration or game panel.** M1102's trained weights and original data split remain fixed. The initial test cohort was opened during two evaluator defects, so it is unusable. A fresh disjoint holdout recovered the analysis pipeline but failed four of five outcome/action gates.

## Frozen model and development data

- 120 complete native games / 60 seat-swapped clusters (C-G, C-D, G-D); 2,908 actor-only public decision rows. Data audit: all actions legal, public views only.
- Train: 1,464 rows / 60 games / 30 clusters. Validation: 722 rows / 30 games / 15 clusters. The 139-feature MLP selected epoch 17 (validation composite loss 0.39497). Model SHA-256 `e283bb068d708839613e3985edc2df62abfc5e50fd1835e69c1e393e4a379898`.
- Original holdout analysis first stopped on an unbound variable, then a missing notation helper. The second failure occurred after test outcomes were loaded, so that cohort is permanently excluded from claims/tuning. Original stops are preserved.
- Analysis repair was exercised on validation records and archived M1101 public views: 722-row calibration/bootstrap serialization and two legal paired counterfactual smoke positions passed. This is pipeline evidence only, not held-out model evidence. Smoke root-ranking latency was 0.9–2.3 s.

## Fresh disjoint holdout (M1102-HO1)

- Preregistered before generation; frozen model/linear baseline unchanged. 30 native games / 15 fresh seat-swapped clusters, 733 public decision rows; all actions replayed legally, actor views contained no hidden racks, and label linkage passed. Evaluation positions and label hashes froze before labels were parsed.
- Calibration: MLP minus linear NLL improvement `0.0296`, cluster-bootstrap 95% CI `[0.0040, 0.0576]`; ECE `0.119` (gate `<=0.10`, fail); W/D Brier `0.3981` vs linear `0.3962`; calibrated spread MAE `47.03` vs linear baseline `40.50` (fail). Holdout contained no draws (370 wins / 363 losses), limiting draw-calibration evidence.
- Six preregistered positions, 16 fresh matched worlds each: model changed 4/6 actions; W/D delta `-0.0260`, position-cluster 95% CI `[-0.1146, 0.0521]`. Phase deltas: early `-0.0469`, mid `-0.0313`, late `0`. Fails positive-W/D and no-negative-phase gates. Root feature/ranking latency median `1.001 s`, p95 `2.039 s`.
- First summary serialization rejected NumPy booleans after all 96 paired rows were durably recorded. The recovery froze inputs/code and reconstructed summaries without replaying worlds or changing criteria. Both original stop and recovery artifacts remain.

All gates were required; only NLL improvement with positive cluster lower bound passed. No opt-in, fresh matches, or default change. Next, keep this model closed and address slow per-action feature construction plus weak calibration only if new independent evidence points to a tractable path; do not tune from either opened holdout.

Artifacts: `M1102_local_outcome_value_preregistration.md`, `M1102_training_result.json`, `M1102_fresh_holdout_preregistration.md`, `M1102_holdout_integrity_audit.json`, `M1102_holdout_analysis_freeze.json`, `M1102_holdout_recovered_result.json`, `M1102_holdout_recovery_freeze.json`, and all original integrity-stop artifacts.
