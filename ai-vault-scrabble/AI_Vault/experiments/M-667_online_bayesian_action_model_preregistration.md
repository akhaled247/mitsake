# M667 preregistration: online Bayesian mixture of opponent action models

**Date:** 2026-11-16, before source implementation, fresh seed reservation, collection, or action-label access.  
**Primary family:** Data/opponent characterization.  
**Secondary family:** Belief state and Bayesian inference.  
**Status:** selected hypothesis; seeds are reserved in `M-667_seed_reservation.md`; split-stream source freeze is required before collection.

## Hypothesis

M640-M641's fixed gamma=1.25 leave-value action model predicts Macondo SIMMING_BOT choices better than gamma=1.0, and M632 independently found value in phase-conditioned action temperatures. Macondo's effective leave coefficient may nevertheless vary across game histories/states. A Bayesian model average over a small fixed grid, updated online from earlier choices within the current game, will improve prequential held-out action log score over fixed gamma=1.25.

This tests uncertainty over the opponent-policy parameter. It does not claim that the action posterior recovers a hidden rack or estimates counterfactual move values.

## Frozen treatment and baseline

On each eligible Macondo play, use the M640 legal-action scores and leave values. For each action `a` and coefficient `gamma`, define:

`p_gamma(a | state, rack) = softmax((score(a) + gamma * leave(a)) / 6)`.

Use the fixed coefficient set **{0.75, 1.0, 1.25, 1.5, 2.0}** with a uniform prior over the five coefficients at the beginning of each game. Before scoring the current observed action, predict with the posterior-weighted mixture `sum_gamma w_gamma * p_gamma(a)`, where weights use only earlier eligible Macondo actions from that game. After scoring the current action, update `w_gamma proportional to w_gamma * p_gamma(observed_action)`. Reset at game boundaries. No priors, coefficients, floors, or updates may be fitted on validation/test choices.

The baseline is the same M640 model at fixed **gamma=1.25** on the same legal actions, acting rack, and scored turns. Any source difference in legality, replay, equity, leave, temperature scale, smoothing, tie handling, or eligible-turn selection invalidates the comparison.

## Cohort and split

After registering the seed block, collect fresh NWL23 Macondo v0.13.9 SIMMING_BOT trajectories with a 16-ply cap, no seat swaps, and capture of `acting_rack_before` for Macondo turns only. Use 40 independent seed/game groups for development (game indices 0-39) and 40 disjoint groups for held-out validation (indices 40-79). Derive no seed from M666. Store all turn data; only Macondo acting-rack labels are used for scoring, and Mitsake rack fields must be absent. Replay every Macondo action for integrity, but include in the primary metric only legal **play** actions with `bag_count_before >= 10`, matching M640's high-bag action cohort. Passes and exchanges remain integrity-checked and are excluded from action-choice scoring. Freeze replay/scoring source and held-out group assignment before opening held-out rack/action outcomes. Development may diagnose implementation/runtime only; the fixed coefficient grid, prior, model, and primary metric cannot be retuned.

The reserved block is **20296048-20296127**: development **20296048-20296087** (indices 0-39) and held-out **20296088-20296127** (indices 40-79). The seed-to-game mapping is frozen in `M-667_seed_reservation.md`.

Require at least 30 held-out game groups and 250 eligible actions after the preregistered replay filter; otherwise report cohort feasibility failure without replacement or changing the filter. Retire all seeds after one collection attempt.

## Primary metric and gates

For every held-out eligible action, compute prequential natural-log probability for the online mixture and fixed gamma=1.25. Define gain as `fixed_gamma_NLL - mixture_NLL`; positive favors the mixture. Average action gains within each game, then equally across complete games. Form a two-sided percentile 95% game-cluster bootstrap interval using 10,000 resamples and NumPy PCG64 seed **6675001**.

Predictive advancement requires: (1) replay/action/rack/tile integrity pass; (2) minimum held-out support; (3) mean gain at least **+0.01 nats/action**; and (4) bootstrap 95% lower endpoint greater than zero. Report action-count and bag-count strata, per-game gains, mixture entropy, posterior weight trajectories, and prediction vs gamma=1.25 during the first four eligible actions. No interim looks or alternative primary metric.

A failed gate rejects this fixed grid/prior/treatment for the registered scope, unless integrity or power failure makes the result inconclusive. No fitting on held-out actions. Any pass is predictive evidence only; a separate downstream decision-value or strength study is required before strategic use.

## Compute and integrity

Collection cap: 3,600 seconds. Use the repository's standard source/runtime freeze and one-attempt process-tree watchdog. Score only complete legal action sets reconstructed from the frozen pre-action board and actual acting rack; independently verify the observed placement is uniquely legal and replay rack/bag/tile conservation. Stop on the first replay/source mismatch, preserve partial data, retire the seed block, and do not analyze labels after a failed integrity gate.

## External transfer and provenance

The model is inspired by online Bayesian opponent-model updates and finite latent-policy belief states; source mechanisms, assumptions, evaluation settings, and transfer limits are in `M-666_post_disposition_three_family_slate.md`. No source code, weights, or poker/traffic data are copied. Mitsake's existing M640 action scorer is the local implementation baseline.

## Next implementation steps

1. Audit M640 scorer/replay and M666 retired-seed boundaries; do not open M666 results.
2. Implement a small pure function for Bayesian log-weight updates and prequential scoring, with deterministic fixtures proving reset, no-current-action leakage, normalization, and equality to fixed gamma when one weight is concentrated.
3. Reuse/adapt M640 replay only after source review; verify hidden-rack capture timing and that Mitsake racks are excluded.
4. M641's 80-game/16-ply trajectory establishes data-independent feasibility; no M667 labels were used in that projection.
5. Freeze source, split, bootstrap, and runner; collect once. Score development from its isolated stream before opening held-out data.
