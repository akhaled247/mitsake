# M692 preregistration: fresh local exact low-bag rack prediction

**Date:** 2026-11-16  
**Primary family:** Belief state, rack inference, and hidden-information modeling (streak 1 after Compute family streak 2).  
**Secondary family:** Data and empirical behavioral models.  
**Status:** Preregistered local predictive comparison; no M692 source seeds reserved or used.

## Rationale and hypothesis

M680 corrected the exact complete-old-rack prior and passed an independent physical-subset oracle. Its local exact update completed within 1.2s on 34/35 states, but its one-shot Macondo collection stopped on a pinned helper panic before any rack prediction or scoring was produced; the partial rack-label trace is sealed and retired. M679 later verified the shared-super-rack action-likelihood path against independent per-rack generation and found a 0.3473 median runtime ratio. M680 therefore did not test its primary prediction claim.

**Hypothesis:** On fresh low-bag (1-3 tiles) NWL23 RandomAgent self-play transitions, the corrected exact action-conditioned posterior yields lower normalized 27-type opponent-rack-composition Brier score than the existing 64-particle T6/gamma=1 posterior, with uniform unseen composition as a secondary reference. This is an in-domain predictive claim only; it does not establish Macondo generalization or improved playing strength.

## Design and data isolation

- Use one eligible transition per local game, after an opponent play with public bag count 1-3, seven-tile observer rack, and valid public tile conservation. Fresh local NWL23 RandomAgent games only; no Macondo helper.
- Before source seeds are reserved, freeze exact and particle predictors, local collector, label-release/replay code, scoring, and all data validators. The collector receives only the public views and observed public transition. It writes public prediction vectors and enough public history for deterministic replay; it never serializes an opponent rack or ordered bag.
- Freeze and hash all prediction vectors and cohort membership before label release. A separate one-shot replayer, with the same frozen game/agent seeds, reconstructs the actual opponent rack composition only after the prediction hash is written. Score once; no tuning, selective exclusion, replacement seed, or rerun.
- Candidate cohort: 40 fresh local source seeds, with at least 20 valid distinct game groups required. Reserve only after the full implementation/runtime freeze. If fewer than 20 eligible groups occur, classify infeasible and do not open labels.
- No use of M680 seeds, positions, partial traces, labels, or prediction outputs; no M642/M676 heldout data. M680's partial Macondo trace stays sealed. M692 local seed IDs will be assigned in the seed ledger after freeze and collision check.

## Predictors and outcome

The exact treatment is the frozen corrected `exact_composition_from_public_transition` path. The particle control uses the frozen M680 T6/gamma=1 sampler with 64 particles and deterministic per-state seed derived from `(game_seed, turn_index)`; no particle-budget change. The uniform comparator is the normalized public unseen-tile composition. All outputs are 27-type vectors over A-Z plus blank, checked finite, nonnegative, and sum-to-one within 1e-12.

Primary metric is paired exact-minus-particle normalized rack-composition Brier, averaged equally by game group. For predicted composition `p` and actual rack composition `q[t]=count[t]/rack_size`, use the established M680 scale `Brier=(1/27)*sum_(A..Z,blank)(p[t]-q[t])^2` (amendment 03). Secondary metric is exact-minus-uniform Brier. Compute a 20,000-resample paired game-cluster percentile interval with fixed seed recorded before scoring. Report eligible count, prediction coverage, exact runtime, particle runtime, and all data-integrity outcomes.

Advancement requires at least 20 valid game groups, perfect public replay/conservation integrity, no hidden-state leakage, and exact-minus-particle mean Brier <= -0.00001 with a 95% interval upper endpoint below zero; exact-minus-uniform must be <= +0.00010. Evidence against requires a 95% interval lower endpoint above zero. Otherwise classify inconclusive. A result does not authorize engine integration or strength claims.

## Cost and falsification

The mechanism is falsified as an implementation if exact posterior differs from the independent physical-subset oracle by >1e-12, prediction vectors violate normalization, replay fails, or hidden rack/order influences cohort selection or predictions. The predictive hypothesis is falsified on this local domain if the paired interval lies wholly above zero. Fewer than 20 valid groups, runtime failure, or integrity failure is infeasibility, not predictive evidence. No threshold changes after outcomes.

## External transfer

Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007, https://ijcai.org/proceedings/2007/239, motivates Bayesian action-conditioned rack inference. M680's exact finite multiset prior integrates old rack/refill uncertainty, while M679's shared super-rack traversal reduces likelihood cost. Transfer remains limited: local RandomAgent choices need not match Macondo's policy, and lower rack-composition Brier alone does not show better decisions.
