# VALUE-108 selective-retention IPW correction: preregistration

**Tree node:** VALUE-108 (parent A108), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before VALUE-108 outcomes.

## Mechanism (frozen)

Correct outcome regression for selective retention of good leaves using
*selective randomized action support* plus a separate *uniform intervention
block*. On every development root (fresh static-equity prefix plies cycling
3,5,7,9,11,13; bag>=20; opponent rack present; top-six guard-feasible play
support with >=2 guarded actions), one guarded action is sampled with logged
propensity, applied, and finished by frozen static-equity continuation to
terminal actor-minus-opponent spread `Y`. Action features are the 12 A101
public/own-rack choice-time features.

- **Selective block:** rank guarded actions by descending immediate score
  (tie by support index); base rank weights
  `[0.30, 0.24, 0.19, 0.13, 0.09, 0.05]` truncated to support size and
  normalized over guarded actions. Sample one action with these uneven
  logged propensities `p(a|r)` (best leaves retained more often). Collect the
  first 240 valid rows from seeds `1300000001-1300000600`.
- **Uniform intervention block:** on disjoint fresh roots from
  `1300100001-1300100600`, sample one guarded action uniformly
  (`p=1/k`, logged), same outcome and features; first 240 valid rows.
- **Candidate (cross-fitted regression + logged IPW residual):** four-fold
  cross-fit by root to obtain out-of-fold ridge regression `Q_oof(phi)`
  (alpha=10, intercept) on the selective block; fit weighted residual ridge
  `R(phi)` on residuals `Y - Q_oof` with weights `1/p(a|r)` (alpha=10,
  intercept). Holdout action value is the mean of the four fold `Q` models
  plus `R`. No realized next rack or future feature enters selection.
- **Control (regression alone, separate uniform block):** ridge regression
  `Q_uni(phi)` (alpha=10, intercept) on the uniform intervention block, with
  no propensity correction.

On fresh holdout roots `1300200001-1300200240` (first 80 valid), every
guard-feasible support action is evaluated by averaging terminal actor spread
over 16 common public worlds `1300400001 + root_index*16 + w` before choice
(never substituting a realized next rack). Candidate and control select the
maximum predicted guard-feasible action; policy value bias per root is
absolute difference between the selected action's predicted value and its
held-out evaluation mean.

Primary gates: candidate absolute policy-value bias at least **20% lower**
than control; inverse-propensity effective sample size
`(sum w)^2/sum(w^2)` divided by selective roots **>=0.40**; transfer F
(control selected-action squared error / candidate squared error) **>1.0**.
If primary gates fail, close fail without policy stage.

Retained A108 policy gates if primary gates pass: candidate bias lower than
control with paired root-bootstrap 95% CI upper <0; candidate evaluation
spread > native and > control; candidate-minus-native paired spread 95% CI
lower >0; all 80 roots complete. Native champion seeds
`1300500001-1300500080`; bootstrap seed `1300600001`. Report bias, ESS,
transfer F, spreads/MP, switches, timing and parity. If all gates pass add
default-off opt-in Searcher option with parity/clock tests; otherwise close.

Seed bands exact-boundary checked before prereg: selective
`1300000001-1300000600`; uniform `1300100001-1300100600`; roots
`1300200001-1300200240`; evaluation worlds `1300400001-1300401280`; native
`1300500001-1300500080`; bootstrap `1300600001`.
