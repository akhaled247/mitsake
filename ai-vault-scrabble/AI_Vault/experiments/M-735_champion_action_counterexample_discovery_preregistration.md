# M735 preregistration: matched discovery of champion-action counterexamples

**Date:** 2026-11-19. **Primary family:** Root candidate generation/action support (family streak 1 after M734 Opponent action/reply). **Secondary:** Search structure and compute allocation. **Class:** diagnostic position discovery; no strength/promotion claim.

## Question and falsifiable hypothesis

Can a low-cost disagreement screen enrich fresh public Scrabble roots for high regret of the *actual frozen champion-selected action*, compared with random roots matched on bag range and branching factor?

**Mechanism:** on each eligible root, run the exact registered champion configuration (`champion-guarded-legacy-depth1`: Rust/NWL23, six candidates, four trials, depth 1, legacy utility, `max_score` reply, exact endgame and guarded score-sacrifice override). Independently score a frozen legal action support consisting of the first 12 native `equity_score_union` candidates plus the champion-selected action if absent. On 8 common public-information hidden-rack/draw worlds, define disagreement score as pilot best-support mean minus the champion action's pilot mean. Select high-score roots. On a disjoint 128-world holdout, compute champion-action simple regret relative to the best mean in this finite support.

The primary contrast is mean regret in mined roots minus mean regret in controls matched before holdout by (a) bag band 1-10 versus 11-20 and (b) legal-move-count caliper within 10% (or 10 moves, whichever is larger). The preregistered practical threshold is +0.50 spread points/root and a paired-root-bootstrap 95% lower endpoint above zero. A 95% upper endpoint <=0 falsifies enrichment; all other outcomes are inconclusive. No result can be called champion strength improvement.

## Source cohort and selection

Generate fresh local NWL23 public trajectories with two `RandomAgent(mode="plays")` seats. Sample one target bag band per game deterministically, balanced across bands 1-10 and 11-20 before collection; retain the first eligible public root in that band with own rack size 7, nonempty opposing rack, and at least 12 unique legal moves. Continue until 80 roots (40/band) or the frozen source frame ends. Retain public board, acting rack, unseen multiset, public scores/history, and no opponent rack or bag order. One root maximum per game.

Within each bag band, rank roots by legal-play count and form deterministic nearest-neighbor pairs without replacement under the registered caliper. For each matched pair, designate the member with larger frozen pilot disagreement as the mined root and its partner as control; ties use ascending `(seed, game_index)`. Rank pairs by mined-root disagreement within each bag band and select the top 10 per band. Require 20 disjoint mined/control pairs total. If fewer than 20 pairs meet the caliper, stop as cohort infeasibility and do not widen the caliper or analyze a partial cohort.

No M733 root, seed, candidate order, descriptor, discovery score, or outcome may be reused. M735's exact generation, pairing, tie-break, world-seed, and bootstrap derivations must be implemented, tested, and frozen before source invocation.

## Evaluation and budgets

For every eligible root, pilot the fixed support on 8 common worlds (support size 12 or 13; record calls exactly). For the 40 selected roots, holdout the identical support on 128 disjoint common worlds. Score each action with the frozen native diagnostic depth-2 evaluator using `transition="legal_state"` and `reply_model="max_score"`; every action in a root/stage uses the same sampled opponent rack for each world and the same evaluator seed for that world. Keep all root-selection signals separate from holdout values. Public state must be immutable and hidden information must be sampled only from the public unseen multiset.

Source frame: local seeds **7350201-7350600**, one-shot, retire the full frame after invocation. Fixture frame: **7350001-7350020**, retire every used fixture seed. Source quota 80 roots; no replacements. Aggregate pilot + holdout compute cap 3,600 seconds; maximum per-root hard cap 180 seconds with killable worker supervision. If the source quota, legal-action parity, tile conservation, timeout, finite-value, inventory, or public-state gates fail, stop and retire the frame without analyzing partial holdout values.

## Tier gates and analysis

Tier 1 must independently reproduce champion-selected moves and demonstrate legality, deterministic seed behavior, exact 12/13-action support construction, matching calipers, paired bootstrap, disjoint world streams, tile conservation, and parent timeout cleanup. Tier 2 is a seed-free one-root end-to-end fixture with complete 8-world pilot and 128-world holdout, no timeout, and repeatable output. Freeze all source, native extension, lexicon, champion defaults, evaluator, analyzer, and seed derivations before reserving/invoking source seeds.

Primary metric: paired mean difference of holdout simple regret, equal weight per matched pair. Bootstrap matched pairs 20,000 times with fixed RNG seed 7351901. Advancement requires delta >=+0.50 and lower 95% percentile endpoint >0. Evidence against requires upper endpoint <=0. Report cohort coverage by bag band, legal-move count, and support size; these are descriptors, not tuning variables. Any threshold, caliper, action support, quota, or world-count change requires a pre-data amendment and fresh fixtures.

## Interpretation limits

The finite support is not a game-theoretic optimum. The depth-2 evaluator is not an independent oracle. A positive result means the screen identifies roots where the actual frozen champion move is weak relative to this support/evaluator, conditional on the matched cohort. It does not show the champion loses games or that changing the move improves general strength. Later competitive validation requires a separate preregistration, new seeds, fair compute accounting, and official promotion gates.

## External method provenance

The discovery screen is related to disagreement-based query selection, including Seung, Opper & Sompolinsky, [Query by Committee](https://doi.org/10.1145/130385.130417), COLT 1992. Their committee-learning guarantees do not apply here; M735 tests a bounded enrichment claim. No external code/data are copied.


## Pre-data amendment 01: deterministic mined/control assignment

Before any M735 fixture/source seed use, align the design text with the frozen pure helper: for each legal-count-matched pair, the higher pilot-disagreement root is the mined member and its partner is control; ties use ascending `(seed, game_index)`. Select the top 10 matched pairs per bag band by the mined member's score. This replaces the earlier unspecified seeded coin flip. It changes no hypothesis, threshold, quota, metric, source frame, world count, or holdout rule.


## Pre-data amendment 02: fixed strata, sampler, and evaluator semantics

Before any M735 fixture/source invocation, freeze these details: for source-frame offset `k=seed-7350201`, assign even `k` to target band 1-10 and odd `k` to target band 11-20, giving 200 game seeds per band; within each game capture the first eligible root whose actual bag count is in its assigned band. This replaces the ambiguous exact target-bag wording and balances the two registered bands without inspecting outcomes.

For root identity `(seed, game_index, turn_index)`, derive `root_seed = little_endian_u64(SHA256(ASCII("M735:root:<seed>:<game_index>:<turn_index>")[:8]))`. Sample 8 common pilot opponent racks with `random.Random(root_seed)` and 128 common holdout racks with `random.Random(root_seed XOR 0x735128)`, drawing `opponent_rack_size` physical tiles without replacement from sorted public unseen multiplicities. Derive each native evaluator seed with `derive_world_seed(root_seed, game_index, world_index, stream)`; the same world rack and evaluator seed are used for every candidate in that world. The fixed evaluator is `native_diagnostic_depth2_trial_value(..., transition="legal_state", reply_model="max_score")`. These amendments resolve implementation details only; hypotheses, quotas, thresholds, matching caliper, support, worlds, seed frame, and holdout separation do not change.


## Pre-data amendment 03: reachable Tier 2 fixture

Before Tier 2 use, reserve fixture seed **7350002** for one local NWL23 `RandomAgent(mode="plays")` vs `RandomAgent(mode="plays")` game. Capture the first public root in bag band 11-20 with rack sizes 7/7 and at least 12 legal plays. Finish the generator game and assert the 100-tile/two-blank invariant. Evaluate the root's champion-selected action and 12/13-action native support with the registered 8-world pilot and disjoint 128-world holdout, under the 180-second worker cap. Store only the public root and feasibility metrics; do not retain or analyze the regret/score values. This fixture seed is disjoint from the M735 source frame and is not strength data. If no eligible root or any check fails, stop and retire 7350002 without replacement. This amendment does not affect source quota or decision criteria.


## Pre-data amendment 04: fixture launcher import-path correction

The one-shot invocation of fixture 7350002 failed before game start because Python script execution exposed `scripts/` but not the engine root as import paths. Seed 7350002 is retired with no game or evaluation data. Add explicit engine and script paths to the preflight before imports, then use fresh fixture seed **7350003** for the identical registered reachable-root feasibility test, same 180-second cap, same 8/128 worlds, and same no-regret artifact. This is a launcher-only correction; no hypothesis, evaluator, candidate support, metric, thresholds, source frame, or strength claim changes. New code and fixture inputs will be frozen before the new one-shot reservation.
