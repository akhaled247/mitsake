# M642 disposition

**Decision:** close M642 as an integrity-valid but inconclusive rack-prediction experiment. Do not promote gamma=1.25 into rack inference or move selection. No strength, EX-182, default, champion, or rung inference.

The preregistered primary improvement criterion was not met: treatment-minus-control mean Brier was -0.00000393 with game-cluster 95% CI [-0.0000492,+0.0000272], whose upper endpoint exceeds -0.00001. The interval also does not meet the preregistered evidence-against condition because its lower endpoint is below -0.00001. The treatment-versus-uniform guardrail failed at +0.00012394 against a maximum +0.00010. Both update-fraction gates passed. Retain the hypothesis as unresolved, not supported and not falsified.

All 80 fresh games completed to 16 plies in 1,485.7 seconds; 78 public states from 78 games were selected. Replay and label integrity passed over 1,280 turn rows. The label-blind predictions and their freeze predate scoring. The collector manifest's omitted derived freeze hash is preserved in the original; the prelabel sidecar correction is documented and hashed. The source freeze and all raw collection artifacts remain available for audit.

The result weakens the assumption that a better action likelihood on an observed actual rack automatically improves a posterior over hypothetical racks. The treatment's posterior was slightly worse than uniform on average, but the confidence interval is wide and budget fallbacks remain material. Do not repeat the same coefficient, particle count, selector, or seed block unchanged. M642 rack labels are not tuning data.

Seeds 20271143-20271222 are spent and retired. The next unreserved Macondo seed is 20271223. The Belief-state family streak is 1. The post-disposition slate chooses M643 in root candidate generation/action support to test a protected-core, diversity-added shortlist mechanism against fresh legal positions and a stronger one-reply reference. No production change is authorized.

See the result report, JSON analysis, prelabel correction record, three-family M643 slate, and active task routing.
