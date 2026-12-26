# M1386 preregistration — replay-verified Macondo reply model

## Hypothesis

A reply policy calibrated from the acting opponent's own rack and board may better predict Macondo v1.0.8 `go auto` choices than max-score. M1385 established the archived turn telemetry omits Macondo's rack/public view; M1386 deterministically reconstructs the actor state from the logged public move sequence and original local game seed, then validates reconstruction against recorded SearchAgent public snapshots. The reconstructed rack is known to Macondo at its decision and will remain transient local data; it is never passed to Mitsake as observed hidden state or written to result artifacts.

## Data integrity and split

Use M1350 control games for model selection and disjoint M1372 game clusters for held-out validation. Replay `Game.new(lexicon, seed)` with the source's seat-swap rack mapping and only completed public move notations. At each logged SearchAgent turn, require exact equality between reconstructed and recorded `public_view_before` (board, rack, unseen multiset, bag, scores, player and rules). Require every logged move notation to resolve uniquely to a legal play/exchange/pass and every transcript to finish its recorded decisions. Select at most 16 Macondo play decisions per source seed by SHA256 of dataset/seed/game_index/turn; reserve the hash-first cluster in each dataset as replay smoke and exclude it from scoring. Use 31 M1350 training clusters and 48 M1372 validation clusters.

For each selected Macondo action, use its reconstructed board/rack to calculate legal plays, max-score ties, and top-three native static-equity moves. Compare max-score, max-equity and LEVEL5-style 0.5/0.3/0.2 choice distributions with a fixed 2% uniform-legal-action floor. Select max-equity or LEVEL5 mix by lower M1350 train cluster-mean log loss; freeze the choice before computing M1372 validation metrics. Do not read any final scores, W/D/L, spreads, rack fingerprints, or future actions for selection or scoring.

## Gate and privacy

Advance only if held-out candidate-minus-max-score log-loss reduction is at least 0.02 nats/action with a 20,000-resample seed-cluster 95% CI lower bound >0. Report top-1/support rate and top-three coverage. This predicts reply behavior only; passing permits a separately preregistered decision-value test, not a strength claim or default change. No new games or official seeds. Reconstructed opponent racks remain in memory only; output aggregate metrics, counts, hashes and replay-integrity summaries without positions, actions, or tile assignments. All NWL23/KLV2 access stays local.

Bootstrap seed 138650001.
