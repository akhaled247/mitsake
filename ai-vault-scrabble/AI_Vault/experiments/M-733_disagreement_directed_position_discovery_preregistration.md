# M733 preregistration: disagreement-directed adversarial position discovery

**Date:** 2026-11-19. **Primary family:** Other - adversarial diagnostic position generation (streak 1 after M732 Opponent action/reply). **Secondary:** Search structure; compute allocation. **Class:** fresh local legal-position discovery diagnostic; not a playing-strength test or promotion candidate.

## Research question and hypothesis

Can a cheap disagreement screen find legal Scrabble positions where the current top-equity action has materially higher regret under an independent fixed stochastic evaluator than positions drawn uniformly from the same reachable-state cohort?

**Mechanism:** at each public root, compare the candidate-0 action from the frozen Rust `equity_score_union` top-12 ordering with the best candidate under a small set of common hidden-rack/draw worlds. A large holdout-world value gap is the discovery score. This transfers the disagreement-selection idea of Query by Committee to Scrabble position mining: choose roots where two plausible decision procedures disagree, then spend expensive independent evaluation there. Unlike classical QBC, our policies are not sampled from a posterior over a hypothesis class, so no information-gain or generalization guarantee is assumed.

**Prediction:** the top 20 pilot-disagreement roots will have higher mean independent-holdout simple regret for candidate 0 than 20 randomly selected roots from the same eligible pool, with at least +0.50 spread points/root and a root-bootstrap 95% lower bound above zero. If the 95% upper bound is <=0, the mining hypothesis is falsified; otherwise below threshold is inconclusive. A pass establishes only diagnostic enrichment for this frozen candidate set and evaluator.

## Fixed states and algorithms

Generate fresh local NWL23 games using two seeded `RandomAgent(mode="plays")` seats and retain at most one eligible root per game. Eligibility is determined without evaluator values: bag count 1-20, acting rack size 7, nonempty opponent rack, and at least 12 unique legal moves. Public root records include board, acting rack, unseen multiset, scores, player, bag count, and public history; never serialize the opponent rack or ordered bag.

For every eligible root, freeze the first 12 unique native-ranked candidates from `equity_score_union`; verify exact Python/Rust ordering parity and legality. Candidate index 0 is the frozen current-policy control.

1. **Discovery screen:** evaluate every candidate on 8 common hidden-rack/draw worlds (96 native calls/root). Use the same world and evaluator seed across all candidates. Discovery score is `pilot_mean(best_candidate) - pilot_mean(candidate_0)`; ties use lower candidate index. No holdout values enter root selection.
2. **Mined cohort:** select the 20 highest discovery scores from the first 60 eligible roots (ties by seed/game index).
3. **Random control cohort:** select 20 roots uniformly without replacement from the 40 roots remaining after mining selection using a preregistered deterministic RNG seed. This keeps the two cohorts disjoint and matches their source-game/order frame.
4. **Independent holdout valuation:** for each selected root, evaluate the same 12 actions on 256 fresh common hidden-rack/draw worlds, with world IDs and evaluator seeds disjoint from all screen calls. The holdout oracle is the best mean among these 12 actions; it is a finite reference, not a game-theoretic optimum.

The primary outcome is candidate-0 holdout simple regret, averaged equally by root. Primary contrast: mined minus random regret. Secondary outcomes: best pilot-action holdout regret, disagreement-to-regret calibration, candidate-choice frequency, and compute/time. No hidden-label prediction or full-game match outcome is claimed.

## Cohort, budget, and seed policy

- One-shot source frame: local seeds **7330201-7330600**; stop at 60 eligible roots or the end of the frame. No replacement or extension. Retire the entire frame after one invocation, including unused IDs.
- Tier 1 fixture seeds, if needed, use **7330001-7330020** and are retired separately before source freeze.
- Local RandomAgent seed derivation, game count, root eligibility, 12-action ordering, deterministic selection RNG, and all world/evaluator seed derivations must be frozen before source seeds are invoked.
- Require 60 eligible roots within the fixed frame; if fewer, stop as cohort infeasibility and do not widen eligibility or score a partial cohort. This conservative floor preserves the 20+20 design.
- Per root hard cap: 180 seconds including candidate generation, pilot, and holdout; parent process enforces termination. Aggregate cap: 7,200 seconds. Any timeout, illegal move, nonfinite value, inventory mismatch, or incomplete matrix invalidates the one-shot run; preserve artifacts, retire all seeds, and do not analyze incomplete values.

## Analysis and falsification

Compute the equal-root mean difference and a 20,000-resample percentile bootstrap interval, resampling 20 roots independently within each cohort, fixed RNG seed `7331901`. Report all 40 root-level regrets and discovery scores only after the frozen cohort is complete. The minimum useful effect is +0.50 points/root with lower 95% endpoint >0. Evidence against is upper 95% endpoint <=0. All other outcomes are inconclusive. Do not change cohort size, thresholds, candidate support, worlds/root, or the reference evaluator after viewing values.

**Confounders/limitations:** pilot disagreement may mostly measure aleatoric rack variance; 8 worlds make the score noisy; candidate-0 regret is relative to a 12-action support; same-game roots are prohibited to avoid clustering leakage; the depth-2 evaluator is not independent ground truth. Disjoint holdout worlds remove direct sampling leakage but not evaluator misspecification. A positive result supports counterexample *discovery efficiency* only and must be followed by independent exact/reference analysis and fresh competitive validation before any strength claim.

## Pre-data clarification 01 (2026-11-19)

Before any M733 fixture or source seed use, clarify the sampling frame: cohort generation uses two deterministic `RandomAgent(mode="plays")` seats as in the repository's public-root collection harnesses; the tested policy remains the frozen equity-ranked candidate-0 action. The fixed root pool is 60, not 40: mine the top 20 pilot disagreements, then sample 20 controls uniformly from the remaining 40. This makes the random control genuinely sampled and disjoint. Increase the fixed source frame to 7330201-7330600 to support the 60-root quota. No thresholds, metrics, candidate support, or native call budgets change.

## Pre-data clarification 02 (2026-11-19)

The first Tier2 fixture invocation used local fixture seed 7330001, but its process result was not captured by the execution wrapper and no durable result artifact was written. Treat the attempt as an instrumentation/publication failure; its status and any values are unavailable and will not be inferred. Retire 7330001 without replacement in the source frame. The next single fixture may use fresh local fixture seed 7330002, and the runner must atomically preserve its result artifact before printing. No thresholds, source roots, or target seeds are affected.

## Tier gates and freeze

Before any seed use: (a) synthetic matrices verify disagreement score and deterministic ties; (b) physical multiset sampler parity and tile conservation pass; (c) all 12 candidates legal with exact Python/Rust ordering parity; (d) pilot and holdout world IDs/seeds are unique and disjoint; (e) all methods/candidate calls are exactly 96 pilot and 3,072 holdout evaluations per selected root; (f) repeated fixed-world evaluation is deterministic and board state immutable; (g) parent timeout kills workers; (h) outputs contain public state only. Freeze source, native binary, lexicon, generator, RNG derivation, analyzer, and hashes before reserving/invoking source seeds.

## External transfer note

Seung, Opper & Sompolinsky, [Query by Committee](https://doi.org/10.1145/130385.130417), COLT 1992, select queries where committee members disagree to obtain informative examples. Their studied learners and information-gain analysis do not cover stochastic Scrabble move values or adversarial-game states. M733 tests the narrower, falsifiable transfer: pilot policy disagreement enriches roots for independent holdout regret. No external code or data is copied.

## Promotion boundary

M733 is a diagnostic-position-generation experiment. No production code/default, champion, Macondo ladder, EX-182, or promotion state changes follow, regardless of result. A successful discovery method may generate development counterexamples only; heldout position sets and any later strength test require a separate preregistration and fresh seed policy.
