# M719 post-disposition three-family slate

**Date:** 2026-11-17. M719 Evaluation family ended at seed-free fixture feasibility before target calls; its ranker is unadjudicated. Evaluation streak=1 after M718 Search. M719 fixture 7190001 is retired, and no source frame was reserved. The M714 development-only ranker/model remains a reusable stepping stone, not evidence of playing strength.

## Independent investigations

### First-principles theorist

The current root support defines which decisions a value model or allocator can ever select. A model improvement cannot recover a strong action that candidate generation omitted. Root support quality can be tested directly against the same independent fixed-support reference without training a predictive model.

### Adversarial critic

MAP-Elites-style novelty can preserve strategically distinct moves, but novelty descriptors can reward irrelevant geometry and dilute an excellent equity prior. M669's endgame QD candidate did not beat its single-objective GP control. Any new test needs an explicit equity backbone, a fixed support width and equal reference calls; broadening the number of evaluated actions would confound selection quality with compute.

### Cross-domain researcher

MAP-Elites and quality-diversity search retain elites in behavior-descriptor cells instead of collapsing the archive to one scalar objective. Transfer the archive concept to legal Scrabble moves: descriptors summarize the resulting move's board exposure/connectivity and leave composition; each occupied cell can contribute one action while a fixed top-equity core protects established quality. This is a testable support-construction mechanism, not a claim that novelty itself improves play.

### Algorithm inventor

Candidate A is an equity-anchored, behavior-cell action support: retain four top-equity moves, then fill eight slots with best-equity representatives from distinct frozen descriptor cells. Candidate support remains 12 actions. A controlled counterfactual reference can measure whether it captures better actions than equity-top12.

### Experimental scientist

Use root-paired regret on new broad-bag NWL23 positions, common hidden-rack worlds across both supports, and an independently frozen 12-action reference panel. Keep action support and call count equal. Stratify descriptive regret by board openness and bag size, but make the overall root-level contrast primary. Do not use the M669 bag-empty cohort or M719/M714 heldout values to tune descriptors.

### Performance engineer

Descriptor extraction is local to already generated legal moves; a small per-cell map adds little decision-time work. The expensive component is still the 1,536-call/root reference, so a deterministic eligible-root and one-root runtime probe must be frozen before fresh local seeds.

## Candidate slate

| Candidate | Primary family | Falsifiable mechanism | Information value, upside, cost, uncertainty |
|---|---|---|---|
| **A. Equity-anchored behavior-cell action support** | Root candidate generation and action support | A fixed 4+8 support containing behavior-cell elites has lower fresh-root regret than equity-top12 at equal width and calls. | Directly tests candidate omission, a structural limit on all later search; high upside, moderate coding/reference cost; uncertainty elevated by M669's endgame result and descriptor design. |
| **B. Pairwise root-value ranking** | Evaluation, utility, learned value or policy models | The M719 ranker has lower fresh-root regret than frozen M714 ridge/equity. | M719 model and Tier 1 are ready, but its preregistered fixture was ineligible; a new fixture protocol is required. High information value, moderate cost, model uncertainty high. |
| **C. Response-conditioned rack belief** | Belief state, rack inference, hidden-information modeling | Conditioning rack support on an observed move-response class improves out-of-sample rack-composition calibration. | Hidden-rack inference has major strategic upside; prior action-conditioned approaches were data/runtime sensitive, so high cost and uncertainty. |

## Selection

Select **Candidate A as M720**, primary family **Root candidate generation and action support** (streak 1). It targets an upstream limitation that constrains every search/evaluation method, holds compute constant, and tests a behaviorally distinct support mechanism. M669 supplies a related endgame stepping stone but not evidence for broad-bag Scrabble; M720 must use fresh positions and a new descriptor freeze. M719's fitted model and M714/M716/M717 heldout data are excluded from M720 treatment selection. Preregister the descriptor, 4+8 rule, root eligibility, equal-call reference, fixture search policy, runtime/memory caps, and stop rules before implementation/data access.
