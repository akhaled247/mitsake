# M1165 preregistration: held-out rank likelihood for Quackle actions

**Question:** Does a learned rank-based static action likelihood predict held-out Quackle decisions better than uniform legal choice or a top-23 shortlist model?

Richards and Amir's IJCAI 2007 model treats the observed action as the highest static score-plus-leave action. M1164 found 34.1% top-1 and 99.0% top-23 under Mitsake KLV2. Quackle's published architecture statically ranks moves and simulates a shortlist of 23. These results motivate a rank distribution, not a deterministic top-1 filter.

## Frozen split

- **Training:** M1164 Quackle turn ranks from M1126 depth2 clusters 1–30.
- **Held-out validation:** Quackle turn choices in the distinct M1126 control arm, clusters 31–40.
- Include legal Quackle plays with bag >=20. Rank by `score + KLV2 leave`; deterministic tie order is move score then existing `tie_key`.
- Fit one geometric rank likelihood on training ranks, `P(rank=r|N) ∝ exp(-lambda*(r-1))`, selecting lambda on grid 0.000–2.000 by training mean negative log likelihood.
- Compare held-out NLL against uniform legal choice and a top-23 shortlist with 1% total probability mass outside the shortlist (uniform within each region). No held-out tuning.
- Select the better baseline by its overall held-out mean NLL; compute the paired cluster bootstrap for the rank model's per-decision NLL improvement over that single selected baseline. Do not select a different baseline per decision.

## Gate and interpretation

Advance to a rack-posterior implementation screen only if fitted rank likelihood beats the better held-out baseline by at least 0.10 nats/action and the paired seed-cluster bootstrap 95% CI for NLL improvement is strictly positive. Report results even if this fails. This is policy-likelihood calibration only, not rack calibration, root improvement, strength, or promotion. No game/official seeds or production change. If the distinct held-out cohort or legality audit fails, stop with no inference.
