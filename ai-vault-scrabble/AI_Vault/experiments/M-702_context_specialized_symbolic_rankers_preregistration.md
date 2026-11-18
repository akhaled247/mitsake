# M702 preregistration: context-specialized symbolic endgame rankers

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after switching from M701 Compute). **Secondary:** evolutionary program search. **Status:** preregistered; implementation, correctness gates, and pre-data freeze required before local seeds. This is an offline decision-value diagnostic, not a playing-strength or promotion experiment.

## Hypothesis and mechanism

A single symbolic action ranker assumes the same feature-to-value relationship across all bag-empty endgames. This may be false: with very few tiles remaining, exact out probabilities, leave burden, and board access can change sharply as the combined rack shrinks.

Treatment: train one compact symbolic GP ranker for each of two public contexts, combined remaining rack size 2-4 and 5-6. At inference, choose the expert using that public count. Control: one global symbolic GP trained over the same complete development cohort. Both use M669's fixed feature grammar, protected arithmetic, legal exact terminal-score-difference labels, and 2,048 candidate programs per evolved expert. The treatment gets 2,048 per context; its total candidate-by-action fitness work equals the control's 2,048 programs over all development actions, up to deterministic integer rounding at the context boundary. Evolution, RNG streams, tie-breaks, and number of program-action evaluations are frozen before labels are exposed. No learned context boundary or neural selector.

**Falsifiable prediction:** on fresh held-out game groups, the contextual selector lowers exact per-game root regret versus the global GP by at least 0.5 points, with a game-cluster bootstrap 95% lower endpoint above zero, while neither context has mean regret more than 1.5 points worse than the global model. If not, the two-regime specialization is not supported at this resolution. Static equity is a secondary reference only.

## Fresh cohort and exact labels

- Generate NWL23 local deterministic Greedy-vs-Greedy games using fresh development seeds **7020201-7020260** (60 games) and fresh held-out seeds **7021001-7021060** (60 games). Use the first reachable, unfinished decision per game with empty bag and combined rack size 2-6; retain at most one state/game. Store legal action identities and full state separately by split. Do not select by score, heuristic, or exact outcome.
- Freeze state membership and source hashes before exact labels. Minimum feasibility is 25 eligible distinct games per split and at least 8 development / 5 held-out games in each of the two rack-size contexts. If any floor fails, stop as cohort infeasibility; no seed expansion or threshold relaxation.
- Exact-label every legal play and pass with the bag-empty minimax solver, using only complete values. Cross-check ten development roots chosen by ascending seed before either exact label file exists, against the independent recursive reference. Any mismatch stops the experiment before held-out labels.
- Keep development and held-out states, labels, hashes, and access scripts separate. Held-out labels remain sealed until both algorithm winners and their hashes are frozen.
- One collection attempt per split; no replacement seeds. Collection cap 900 seconds; exact labeling cap 1,800 seconds; evolution+scoring cap 1,800 seconds. Any cap stops at the relevant gate and leaves held-out labels unopened.

## Representation and evolution

Use the fixed M669 symbolic grammar: terminals `move_score`, `score_diff_after_move`, `leave_value`, `leave_tile_points`, `leave_count`, `vowel_consonant_imbalance`, `board_occupancy`, `opened_triple_word_count`, `opponent_rack_points`, static `equity`, and constant 1. Operators are add/subtract/multiply/protected divide/min/max/abs/negate; clamp intermediate outputs to [-1e6,1e6], protected division returns the numerator for denominator magnitude <1e-9. Limit trees to 31 nodes and depth 6. Invalid/nonfinite trees receive worst fitness.

Each arm uses the same 64-program initial population (seed 7025000), subtree mutation/crossover/structural mutation rates 0.70/0.20/0.10, and 2,048 unique candidate evaluations per model. The global model evaluates each program across all development games. Each contextual model evaluates its programs only on its fixed context. Total candidate-action feature evaluations across two contextual experts are budget-matched to the global arm. Use mean per-game exact regret for fitness, complexity then canonical program ID for deterministic ties. Freeze program source, all RNGs, and code before labels are opened. Do not inspect held-out labels during evolution.

## Metrics and gates

Primary metric: per-game held-out regret difference `global GP regret - contextual GP regret`, equally weighted by game. Estimate 95% uncertainty with 10,000 bootstrap resamples of whole game groups, NumPy PCG64 seed 7025001. Positive values favor contextual experts. Secondary metrics: each context's regret delta vs global, static-equity regret, and action agreement with exact best.

Advancement within this offline research track requires all of:

1. cohort and label integrity pass, all ten independent development oracle checks exact;
2. minimum split/context game counts pass;
3. contextual minus global primary result meets mean improvement >=0.5 and bootstrap lower endpoint >0;
4. neither context has mean regret >1.5 points worse than global;
5. both models use the frozen identical feature grammar, legal action set, and matched candidate-action evaluation budget.

A pass only justifies a later fresh strategic-value study. It does not authorize engine integration, a default/champion/EX-182 change, or a Macondo strength claim. If the primary interval crosses zero or misses 0.5, do not tune on these held-out positions; archive and choose a new family/hypothesis.

## Correctness and integrity

Validate tile conservation, state replay, legal-action identity, exact transition parity, complete minimax values, pass handling, no hidden information beyond the current player's own rack in the position record, split disjointness, and immutable hashes. Never serialize the opponent's rack or unseen bag order in public cohort artifacts. The scorer accepts only frozen selected programs and held-out label files; fail closed on hash or cohort mismatch. No partial exact values are admitted.

## Preregistration source and transfer

M669 is a prior result only; its states, labels, programs, and held-out outcomes are prohibited as M702 inputs or tuning data. The transfer source is Faldor et al., “MAP-Elites with Descriptor-Conditioned Gradients and Archive Distillation into a Single Policy” (2023), https://arxiv.org/abs/2303.03832. Mechanism inspected: retrieve/condition policy behavior on a descriptor and distill/archive diverse behavior; assumptions include policy-gradient training and robotics control. M702 transfers only state-conditioned specialization across an explicit public descriptor. Their locomotion results do not establish a Scrabble benefit. No source code is copied. M669's exact-endgame result and GP/QD comparison are documented in `M-669_disposition.md`.

## Protocol decision

No code, cohort, labels, or data seeds have yet been used for M702. Any change to the contexts, objective, program budget, thresholds, or split after implementation begins requires a dated preregistration amendment before affected data are used.
