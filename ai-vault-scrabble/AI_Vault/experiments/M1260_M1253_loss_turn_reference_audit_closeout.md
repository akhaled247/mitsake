# M1260 closeout: retrospective M1253 loss-turn reference audit

## Result

**Protocol deviation:** the runner requested `candidates=12` from the `equity_score_union` policy. That policy unions the top N equity and top N score plays, so the actual pool was 12-24 roots, not at most 12. The result artifact records each row's actual root keys. The finding below therefore concerns the wider union; it cannot establish that a correctly capped 12-root pool has the same behavior.

The sample contained 24 distinct SearchAgent turns, four from each win/loss by early/middle/late stratum. Every actual played action appeared in the union of the top-12 equity and top-12 score plays.

The best top-12 root chosen on 32 discovery worlds exceeded the played action by +0.52 points on the 32 held-out worlds for sampled losses (stratified position/world bootstrap 95% CI [-0.29, +0.32]). For sampled wins the estimate was +2.70 points (CI [-0.35, +4.46]). The loss-minus-win difference was -2.19 (CI [-4.14, +0.05]); the overall equally weighted estimate was +1.61 (CI [-0.32, +2.39]). All intervals cross zero.

## Interpretation and limits

This small retrospective sample gives no credible evidence that the sampled M1253 losses are explained by large root-choice regret within the evaluated wider union. The mean is a selection-conditioned depth-2 reference estimate, not causal game regret. The 12 sampled losses and wins are too few to exclude smaller or position-specific effects, and the legacy depth-2 reference is not game-strength ground truth. No strength, default, or champion inference follows.

## Reproducibility

- Preregistration: `M1260_M1253_loss_turn_reference_audit_preregistration.md`
- Frozen sample: `M1260_M1253_loss_turn_sample_freeze.json`
- Full values, sampled IDs and source hashes: `M1260_M1253_loss_turn_reference_audit.json`
- Runner: `../../../mitsake/scripts/m1260_m1253_loss_turn_reference_audit.py`
- Runtime: 238.65 s wall / 234.38 s process CPU
- No games, official seeds or engine changes were used.
