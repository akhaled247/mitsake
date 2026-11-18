# M680 amendment 01: restore the unconditional old-rack prior

**Recorded:** 2026-11-16, before any external M680 seed reservation or label collection. **Reason:** independent first-principles audit found that the initial implementation inherited M676's incorrect residual-rack prior. This is a correctness repair to the same preregistered exact-prediction hypothesis, not a new treatment or a result-driven threshold change. It is authorized under the Research Diversity Policy's protocol/correctness-repair exception.

## Factual correction

Let `U[t]` be the public unseen count after subtracting the observer's known draw but before removing the opponent's observed play, `p[t]` the played tile multiset, and `r[t]` the opponent's old residual rack after the play. The full pre-play rack is `h[t]=p[t]+r[t]`. Under a uniformly drawn hidden rack of size `R`, its prior mass is proportional to:

`product_t C(U[t], p[t] + r[t])`.

The prior is **not** proportional to `product_t C(U[t]-p[t], r[t])`, which treats the played tiles as if they had been conditioned into the rack independently of their probability under the original rack draw. The existing M676 helper used the latter weight. M676's physical-subset tests checked normalization for the residual pool, but did not compare against the full pre-play rack prior; its claim of exact Bayesian rack integration is therefore unverified and the corresponding predictive claim remains untested. M676 data were never collected, so no label or measured prediction is affected.

M680 is corrected to enumerate each residual support item but weight it by the full-rack hypergeometric multiplicity above, then multiply by the same frozen T6/gamma=1 action likelihood. Given `r`, the post-play refill pool is `U-p-r`; integrating a refill of `q` tiles still has exact conditional mean `q * (U-p-r)[t] / sum(U-p-r)`. This amendment changes only the implementation's prior weighting to the mathematically correct full-rack prior. The comparison arms, target, metric, thresholds, and prediction hypothesis remain unchanged.

## Required repair and gates

1. Add an independent oracle that enumerates complete old rack multisets directly from `U`, weights each by its physical-subset probability, retains only racks containing `p`, applies likelihood by complete old rack, explicitly enumerates refills, and computes the target composition.
2. Require the analytic M680 composition to match that oracle within 1e-12 across exhaustive tiny pools, including duplicates/blanks and zero/nonzero refill. Do not use the M676 exact posterior helper as the oracle.
3. Freeze corrected source and native inputs under a new runtime freeze. The initial M680 local cohort (seeds 6800001-6800040) is preserved but **retired for the corrected candidate**; it only measured the superseded, mathematically invalid implementation. It contributes no correctness or runtime evidence to the repaired implementation.
4. After Tier 1 passes, reserve one new local label-blind cohort **6800101-6800140**, one state/game, with unchanged 1,200ms >=75% and 2,000ms maximum criteria. This is a correctness-repair feasibility run, not replacement of Macondo data: no Macondo seed was reserved, no label was read, and no strength or predictive result exists. Any failure closes M680 with no further rerun.
5. Only after corrected Tier 1/2 and full pipeline source freeze may the original fresh Macondo seed plan 20296238-20296417 be reserved. No M676/M642 labels, outcomes, or local states are reused.

The previous M680 local JSON remains immutable. Its 38-call runtime statistics are retained as a superseded-implementation diagnostic and must not be pooled with, compared as a treatment result, or cited as feasibility evidence for corrected M680.
