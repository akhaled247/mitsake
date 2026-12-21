# M1169 closeout: reply-policy prediction did not improve root choice

**NO ADVANCE.** The geometric-rank model had replicated Quackle immediate reply-score prediction, but the frozen root-transfer screen on 12 views from six disjoint M1126 control clusters showed no root-value gain. It changed **3/12** roots; mean exact-rack rank-policy utility gain over the max-score-selected root was **-0.593 points/view**, with paired cluster-bootstrap 95% CI **[-1.422, -0.014]**. Both early and middle strata were negative (-0.318 and -0.869). The registered +1.0 gain, positive-CI, and no-harm gates failed.

All 12 public root sets were legal and unchanged. Each arm used 32 common public racks/view. Exact Quackle racks were checked against public unseen inventories and used only after the fixture freeze; actual replies were legal on the recorded roots and their scores matched traces. Runtime was **731.9 s**.

The rank policy improves immediate score prediction on independent held-out views (M1167/M1168) but that gain does not transfer to the six-root decision proxy; this root screen points in the opposite direction. Do not integrate or retune the policy on these views. This remains a restricted modeled utility, not an observed counterfactual or strength result. No production/default/match/seed changes.

Artifacts: preregistration, public fixture freeze, runner, progress log, and `M1169_rank_reply_model_root_transfer_results.json`.
