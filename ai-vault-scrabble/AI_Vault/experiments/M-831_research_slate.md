# M831 research slate after M827-M830

**Date:** 2026-11-22. These perspectives were evaluated sequentially; no seed or outcome data was used to choose the next experiment.

## Divergent hypotheses

| Perspective / family | Hypothesis | Evidence, limitation, smallest falsifier |
|---|---|---|
| **First-principles sampling** | The hidden rack is drawn from a known finite multiset. Linear rack-feature adjustment can be noisy (M828); instead, exact conditional estimation by a small categorical partition may remove between-class sampling variance without fitting coefficients. | Partition opponent racks by blank count 0/1/2, compute each exact class probability by hypergeometric counting, sample independently within each nonempty class, and combine class means using exact weights. Compare equal-budget IID common worlds. First falsifier: nonlinear synthetic action values with known means. |
| **Adversarial critic / belief state** | Uniform hidden-rack sampling may ignore opponent-action evidence, but an action-conditioned posterior may improve decisions. | M704 found some action-likelihood signal, while M739 failed held-out likelihood and several posterior/rangefinder systems were costly or inconclusive. Do not repeat policy-posterior likelihood fitting. A future alternative would need a new sufficient statistic and a held-out calibration diagnostic. |
| **Cross-domain / search structure** | Root decisions may benefit from changing value decomposition, not only sampling. | M737's batched 12-action policy repeatedly missed its local clock; M736's shared-frontier batch kernel was exact and faster in a diagnostic. A future incremental frontier design is possible but must remove state-dependent reply generation before strategic testing. |
| **Program / evaluation search** | A diverse set of compact action programs may reveal rules absent from current equity. | M669's QD did not beat scalar GP on held-out exact endgames; M730 lacked full-phase labels. Do not resume QD until a robust, deterministic, multi-phase label source exists. |
| **Selected** | **Fixed blank-count stratification**, not adaptive allocation initially. | It is structurally distinct from M827 regression controls, M790/M791 stopping, M830 move support, and opponent-likelihood models. It is cheap to falsify and has exact class probabilities. Keep a separate later slot for Neyman allocation only if fixed stratification reduces action-contrast variance. |

## External transfer audit

- Carpentier & Munos, [Finite Time Analysis of Stratified Sampling for Monte Carlo](https://proceedings.neurips.cc/paper_files/paper/2011/file/872488f88d1b2db54d55bc8bba2fad1b-Paper.pdf), NeurIPS 2011. Mechanism: treat strata as arms with known probability weights; estimate the target as the weighted sum of within-stratum means. If within-stratum standard deviations were known, variance-minimizing allocation is proportional to weight times standard deviation; their MC-UCB uses confidence upper bounds on standard deviation to adapt allocation and analyzes finite-budget excess error. Assumptions include fixed strata, independent samples conditional on a stratum, known weights, and bounded outcomes for the finite-time concentration analysis. Original setting is Monte Carlo integration, not games. M831 transfers only exact weighted conditional estimation and tests proportional fixed allocation first; no source code is copied.
- Etoré & Jourdain, [Adaptive optimal allocation in stratified sampling methods](https://arxiv.org/abs/0711.4514). Mechanism: estimate within-stratum variance while sampling and adapt subsequent allocation toward the Neyman proportions; proves asymptotic optimality/CLT under its assumptions. Original application includes option pricing. The asymptotic claim does not establish benefit at Mitsake's small 64-world budget, so this is a possible follow-up, not M831's treatment.

## Current research constraints

M827 synthetic result did not transfer to M828 actual roots. M829 was a pre-evaluation harness stop. M830 changed support sets but selected the same move on all six roots, with higher selection cost. Do not retune or replay these cohorts. Keep champion/defaults fixed. Use local NWL23 only; cloud processing remains blocked by the M815 rights audit, and M796's competitive host limitation remains unresolved.
