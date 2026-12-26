# M1433 preregistration — public opponent reply-threat calibration

## Hypothesis

On Search turns with 1–14 tiles in the bag, the public unseen-tile distribution can predict whether the next pinned Macondo `go auto` reply has a score of at least 50. If the signal is calibrated, opponent reply threat may be a useful value component for pre-endgame action selection.

This is a retrospective development diagnostic on the completed, independently audited M1372 panel. It does not use hidden racks or game winner/spread as input. Observed next-reply score is the prediction target; game outcomes are used only in a secondary descriptive breakdown after the predictive result is fixed.

## Frozen procedure

- Pair each Search decision with the immediately following Macondo decision from the same completed game.
- Eligible phase: Search's public bag count before its move is 1–14; both actions completed.
- Select every fourth eligible pair in source stream order, without outcome filtering. Expected sample: approximately 116 roots.
- Reconstruct only the public board and acting Search rack after the logged Search move. Sample 64 opponent racks without replacement from that root's public unseen multiset; use a deterministic root-specific stream and common NWL23 native move generation.
- Predictor: empirical probability that the sampled opponent rack has a legal reply scoring at least 50; secondary predictor is mean sampled maximum legal reply score.
- Primary metrics: ROC AUC for observed Macondo reply score >=50 and Brier improvement over a leave-one-pairing-cluster-out prevalence predictor. Secondary: mean absolute error for maximum-score vs observed reply score, calibration bins, and descriptive close-loss/win breakdown.
- Bootstrap by M1372 pairing key, 20,000 replicates, fixed seed 14330001.

## Advance rule

Advance to a new prospective development sample only if AUC is at least 0.60, its 95% pairing-cluster bootstrap lower bound exceeds 0.50, and Brier improvement is at least 0.01. Otherwise close this threat-calibration line. Any later game-strength test requires a separate prospective protocol and fresh match seeds. No champion or default change is authorized here.
