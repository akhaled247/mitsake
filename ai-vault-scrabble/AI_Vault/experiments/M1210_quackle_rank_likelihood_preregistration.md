# M1210 Quackle move-rank likelihood calibration

**Route: retrospective public-policy diagnostic only.** M1164 found Quackle chose Mitsake's `score + KLV2 leave` top move on 34.1% of 616 decisions and suggested calibrated likelihood rather than a deterministic argmax. M1210 uses a cluster-held-out rank-bin policy to test whether Quackle move rank is predictable better than the current fixed-temperature softmax. It does not test hidden-rack prediction, root transfer, or playing strength.

## Data and split

Use integrity-passed M1126 Quackle Toronto `decision_start`/`decision_complete` pairs from the 80 traces, bag count >=20 and play actions only. The decision-start view contains Quackle's acting rack and public board, used to generate its legal actions. Do not read game summary results, scores, spread, or winner; do not use later state or hidden tiles. Group by the 40 paired seed clusters. Five folds use `fold=(cluster-1) mod 5`, with each fold held out completely from its rank-frequency fit.

Rank legal moves by current `score + KLV2 leave`, then move score and deterministic `tie_key`. For the rank-bin policy use selected-move percentile bins `[0,.01), [.01,.025), [.025,.05), [.05,.10), [.10,.20), [.20,.40), [.40,.70), [.70,1]`, with symmetric Dirichlet smoothing alpha=0.5. Within a bin, divide its learned probability mass equally among that state's legal moves in the bin. Compare held-out mean negative log likelihood (nats/action) against normalized softmax of static equity at the existing temperature 6.0. Report fold metrics and paired per-cluster NLL improvement (positive favors rank bins), with a 20,000-resample cluster bootstrap and fixed seed `1210001`.

## Decision and limits

Support a distinct held-out rack-prediction screen only if NLL improves by at least 0.02 nats/action and the cluster-bootstrap 95% CI lower bound is above zero. Otherwise reject this rank-bin model for this cohort. This remains retrospective Quackle policy calibration; it cannot establish Macondo policy fit or a playing-strength gain. No engine source/default, game, official seed, or champion changes.
