# M1168 closeout: rank policy independently predicts Quackle reply scores

**Replication passed; advance to root transfer.** On 12 disjoint M1126 control clusters (six early, six middle; 64 public racks/view), the fixed M1165 geometric-rank model reduced Quackle reply-score MAE from **18.97** under the current max-score reply assumption to **11.77**. The mean reduction was **7.19 points**, cluster-bootstrap 95% CI **[2.61, 11.03]**. Public predictions differed by at least one point in all 12 views; phase gains were +6.99 early and +7.40 middle. Exact-rack conditional MAE was 3.84 vs 10.25.

All registered gates passed. This replicates M1167's positive point estimate on a disjoint trace cohort and now supports testing root transfer. It does not show better root decisions, full-game strength, or production clock cost. No engine/default/match/seed changed. Runtime: **189.7 s**.

Artifacts: preregistration, public fixture freeze, runner, progress log, and `M1168_rank_model_reply_score_replication_results.json`.
