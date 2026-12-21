# M1167 closeout: reply-score model promising, confirmation gate missed

**Result: NO ADVANCE; INDEPENDENT REPLICATION JUSTIFIED.** On 12 public views from 12 M1126 control clusters (six early, six middle; 64 public racks/view), the calibrated geometric-rank model predicted Quackle's immediate reply score with mean absolute error **13.41**, versus **18.70** for the current max-score reply assumption. Mean MAE reduction was **5.29 points**, but the cluster-bootstrap 95% CI was **[-0.41, +10.41]**, so the registered positive-lower-bound gate failed. Candidate and baseline public predictions differed by at least one point in all 12 views; early and middle MAE reductions were +2.84 and +7.75. Exact-rack conditional MAE was 5.88 vs 7.08.

All actual Quackle replies were legal on the recorded racks and boards, and computed scores matched trace scores. The 64 public racks/view were sampled from the frozen unseen inventory. Runtime was **374.1 s**. The point estimate is useful but uncertain; do not integrate or call this a strength result. An unchanged independent replication on disjoint M1126 control clusters is registered next.

Artifacts: preregistration, public fixture freeze, runner, progress log, and `M1167_rank_model_reply_score_prediction_results.json`.
