# M1209 Macondo move-rank likelihood calibration

**Route: retrospective public-policy diagnostic only.** M1164 found that Quackle selected Mitsake's static top move on 34.1% of 616 decisions and recommended calibrated likelihood rather than deterministic argmax. M1209 tests whether a simple empirical rank distribution predicts held-out Macondo v0.13.9 SIMMING choices better than Mitsake's current fixed-temperature softmax. It does not test hidden-rack prediction, root transfer, or playing strength.

## Data and split

Use only the integrity-passed actor-only Macondo decision records from M1099, `M1099_turn_progress.jsonl`, at bag count >=20 and with a legal play. The opponent's own rack in each record is used only to construct its legal choice set and rank the recorded action. No game result, spread, winner, future rack, or hidden state is used. Split by the 20 existing M1099 seed clusters into four deterministic folds: test clusters where `cluster_index % 4 == fold`; train on all other clusters. No records from a test cluster may fit its model.

Rank legal moves by current `score + KLV2 leave`, then move score and existing deterministic tie key. For the rank model, use the observed training frequency over these fixed percentile bins: `[0,.01), [.01,.025), [.025,.05), [.05,.10), [.10,.20), [.20,.40), [.40,.70), [.70,1]`. Apply symmetric Dirichlet smoothing alpha=0.5. Conditional on a bin, assign equal probability to each legal action in that bin. Compare held-out mean negative log likelihood in nats/action with the existing normalized equity softmax at temperature 6.0. Report each fold and seed-cluster bootstrap 95% CI for the paired per-cluster NLL improvement (baseline minus rank model; positive favors rank model; 20,000 resamples, fixed seed 1209001).

## Decision and limits

Support further model development only if the held-out NLL improvement is at least 0.02 nats/action and the cluster-bootstrap 95% CI lower bound is above zero. Otherwise reject this rank-bin model for this cohort. Either result is exploratory because the trace is retrospective and the model is tested on the same opponent family used to collect its train folds. No engine policy, source default, official seed, game, or strength claim changes. A passing result would still require a distinct hidden-rack predictive test and root-transfer evidence before implementation.
