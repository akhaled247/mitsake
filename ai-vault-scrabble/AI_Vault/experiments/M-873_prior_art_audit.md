# M873 prior-art and novelty audit

**Date:** 2026-11-22. This audit narrows the selected Belief-family hypothesis before any implementation or data.

## Existing mechanisms found

- `mitsake/scrabble_engine/profile_rack_inference.py` (M697) enumerates physical rack multisets and applies profile-conditioned legal-action likelihoods.
- M676 implemented exact low-bag action-conditioned rack beliefs and stopped at a preregistered latency gate; it did not establish predictive or strength value.
- M840 implemented exact joint current-rack / persistent exchange-style posterior. Its synthetic Brier gain was 0.0435% against a 5% gate. A post-run diagnostic found preferred-action disagreement mass of 2/15, 29/120, and 0 across three pools. Do not reuse its episodes or tune its posterior.
- M844 implemented exact rack posterior from score-greedy lapse likelihoods. Its original selection was corrected as redundant with `opponent_belief.py`, EX-222, M528, EX-230, and M638; the worker also stopped before data. Do not repeat or use M844 toy outputs.
- M738 used a quality-diversity archive and pilot regret/disagreement to discover strategically difficult root positions. Its source collector failed before archive evaluation. This is a related state-selection primitive, but its objective was root regret/support, not latent-style identifiability or belief calibration.
- M859 tested exact multi-query value of computation in a synthetic finite problem; it did not select Scrabble public contexts for opponent-style information.

## Novelty boundary and decision

Reject as redundant any M873 treatment whose core is merely a new action-likelihood formula, rack posterior, softmax temperature, or passive calibration cohort. The selected mechanism is narrower: **select public Scrabble observation contexts by expected information gain about latent opponent policy type, marginalizing hidden rack uncertainty, then compare held-out posterior scoring with random phase/action-count-matched contexts**. The selector's treatment is the observation-context acquisition rule; existing inference primitives may be reused only as frozen baselines/oracles and must be attributed.

The active selector must be computed using discovery contexts only. Held-out contexts/seeds cannot influence the acquisition score or thresholds. Before implementation, test whether any earlier registered experiment used mutual-information or expected style-posterior-entropy reduction to select opponent-action observation contexts; if found, stop and re-slate. No seed block is reserved yet. Any eventual game runner must integrate the M872 reservation guard and fail before `Game.new` on a schedule mismatch.

## Transfer sources

POMCP's history-tree plus belief-particle separation (Silver & Veness, NeurIPS 2010) motivates marginalizing latent states when evaluating an observation's information value, but its POMDP convergence statements do not establish a Scrabble result. Macondo docs state that ordinary Monte Carlo uses random opponent racks/replies; the active selector would target states where that reply behavior is more diagnostic. Source links and licensing/provenance limits are in `M-873_three_family_slate.md`; no external code is copied.
