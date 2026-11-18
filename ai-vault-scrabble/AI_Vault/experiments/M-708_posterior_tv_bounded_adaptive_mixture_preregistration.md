# M708 preregistration: posterior-TV-bounded adaptive rack likelihood mixture

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 2 after M707). **Secondary:** compute allocation/metareasoning. **Class:** rack-posterior approximation feasibility; no move-strength claim.

## Hypothesis and mechanism

M707's exact score-weighted likelihood mixture failed its 500ms local feasibility gate. M704's frozen temperature marginals concentrate much of their mass on a small number of components, but M707's fixed exact kernel still evaluated every component. M708 tests an anytime prefix mixture: evaluate temperatures in descending frozen weight, accumulate rack likelihood contributions, and stop only when the remaining component mass implies a conservative total-variation bound on the normalized rack posterior no larger than 0.10.

For sampled proposal racks `i`, let `pi_i` be their normalized proposal/prior mass, `p_im` the observed-action probability at temperature component `m`, and `w_m` its frozen M704 phase weight. For evaluated prefix `S`, define `a_i = pi_i * sum_(m in S) w_m p_im`, `A = sum_i a_i`; residual upper mass is `R = sum_i pi_i * sum_(m not in S) w_m`. Since each omitted action probability lies in `[0,1]`, omitted likelihood mass `B` is between zero and `R`. The exact posterior is a mixture of the normalized prefix posterior and normalized omitted contribution, so `TV(q_exact,q_prefix) <= B/(A+B) <= R/(A+R)`. Stop when this bound is <=0.10. If `A=0`, evaluate another component; if all components are exhausted, return the exact mixture. Never renormalize the selected component weights before accumulating `a_i` (normalizing `a` across racks already yields the prefix posterior).

The bound is only as useful as it is tight. Failure to stop early is an informative negative result. This experiment tests the rule and implementation; it does not assume that M704 weights are a true Bayesian posterior.

## Preregistered protocol

Tier1 must include algebra/property tests comparing the bound with exact TV over arbitrary finite nonnegative priors and component probabilities in `[0,1]`, edge cases (`A=0`, zero tail, repeated rack keys), deterministic descending-weight ordering, and exact all-components parity with M707. Native per-temperature action likelihoods must retain the M707 duplicate/blank and shared-super-rack oracle guarantees. Correctness is a hard gate.

Tier2 uses 20 fresh local legal transitions, ten high-bag and ten low-bag, with five transitions/profile/phase. Retire local frame **7080201-7080220** after one run. For every transition, draw the same 64 physically supported proposal racks for the adaptive and exact full-mixture arms; retain proposal masses. Compare normalized rack posteriors to the full-mixture oracle and record the certified TV bound, actual TV, components evaluated, elapsed update time, and public tile-support integrity. No hidden true rack or post-action outcome may be used.

Feasibility gates, fixed in advance: every actual TV must be <= its reported certified bound plus `1e-12`; at least 75% of transitions must stop with bound <=0.10 after at most three components; at least 75% must complete adaptive evaluation within 500ms; all posteriors must normalize and obey public tile counts. The exact oracle is diagnostic and is not charged to the candidate's 500ms update budget. No Macondo seeds are reserved for M708. If any Tier1 gate fails, do not run Tier2. If Tier2 misses a gate, dispose without Macondo data and do not tune the threshold on this cohort.

Passing proves only local approximation/feasibility. Any predictive Brier test requires a separate preregistration and fresh complete-game data; no M705/M707 labels or outcomes may be used for fitting, tuning, or scoring. No production/default/champion/EX-182 change.

## Seed and runtime controls

The local frame is 7080201-7080220, unused and unreserved at preregistration. The M707 local frames 7070201-7070220 and 7070301-7070320 are retired and must not be repeated. Next unused Macondo seed remains 20296618; M708 does not consume Macondo seeds.

## Falsification

The mechanism fails if the bound ever understates exact posterior TV, if it commonly requires four or more components, or if it cannot meet the registered 500ms feasibility gate. An overconservative but valid bound is classified as algorithmic infeasibility for this stopping rule, not evidence that score-weighted model averaging is predictively false.
