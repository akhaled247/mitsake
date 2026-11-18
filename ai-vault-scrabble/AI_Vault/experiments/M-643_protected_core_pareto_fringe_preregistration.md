# M643 preregistration: protected-core Pareto fringe root shortlist

**Date:** 2026-11-15. **Primary family:** Root candidate generation and action support (streak 1). **Secondary family:** Search structure. **Class:** fresh legal-state one-reply decision-regret diagnostic; no competitive-strength claim.

## Hypothesis

The current E4+S8 shortlist can omit an action whose board exposure and leave profile are useful against plausible hidden opponent racks. A fixed-size treatment that protects its eight highest-equity actions and fills four remaining slots from a continuous Pareto frontier over immediate score, static equity, and opponent premium-square exposure will reduce mean one-reply regret against a full-legal-action reference, at the same 12-action slate size and the same eight hidden-rack worlds per action.

The mechanism differs from M612's fixed 4x3 score/leave cell replacement: M643 preserves the E4+S8 core and uses non-dominated sorting with crowding distance on three continuous features, including board exposure. M612's negative support result is not an input for parameter tuning; it motivates the protected-core invariant.

## Fresh public-state cohort

- Generate 64 independent local NWL23 games from seeds **64310001-64310064** using the deterministic state generator frozen before value evaluation. This is local randomized self-play, not a Macondo match cohort. At each turn, the policy samples uniformly from the eight highest static-equity legal plays; if no play exists, it follows the frozen exchange/pass rule.
- From each game, select only the first root decision at or after ply 8 with bag size >=10, a seven-tile acting rack, and at least 40 legal plays. Require at least 24 selected states from 24 distinct games. If coverage is below 24, stop before any oracle value calls and classify the cohort infeasible; do not relax the selector or replace seeds.
- Freeze only public board, acting player's rack, unseen multiset, opponent rack size, bag size, score, state/game identity, and complete legal root-action identities. Do not serialize the actual opponent rack or bag order. Never use M642 streams, predictions, rack labels, or scores.

## Candidate treatments

- **Control:** current E4+S8 root action set: top four by static equity and top eight by score, deduplicated and ordered by static equity; cap at 12.
- **Treatment:** take the eight highest-static-equity actions within that control set as a protected core. For every remaining legal root action, compute `(score, static_equity, -exposure_penalty)` with stable action identities. Apply deterministic NSGA-II-style non-dominated sorting; within each front, rank by normalized crowding distance, then static equity, score, and stable tie key. Add four distinct actions in that order. If the legal pool cannot fill the fringe, fill from the remaining control actions in control order. Sort the final 12 by static equity for evaluation.
- Candidate generation must be independent of hidden-rack worlds and oracle values. Both arms have at most 12 distinct legal actions; the treatment must contain the protected core and exact top-equity action.

## Independent one-reply oracle

For each frozen state, draw eight seven-tile opponent racks without replacement from the public unseen multiset using the fixed per-state world seed map rooted at **64320001**. Reuse the same eight worlds for every full-legal root action and both shortlist arms. After each root action, enumerate the opponent's complete legal reply set for each sampled rack and compute `U(action, rack) = root_score - max_opponent_static_equity`. This is an exact immediate-reply calculation conditional on each sampled rack; it is not a full-game value or strength oracle. The full-action reference selects the action with greatest mean U over the eight worlds. Each shortlist selects the action with greatest mean U among its 12 actions. Stable placement identity and deterministic tie breaking are frozen.

Primary per-state metric is treatment regret minus control regret, where each regret is the full-action reference mean U minus the chosen shortlist mean U. Aggregate equally by selected game and use 20,000 whole-game bootstrap resamples with seed **64350001**.

## Gates and interpretation

- Correctness gate: every frozen action and shortlisted action must uniquely match the full legal generator; treatment retains the exact top-equity action and protected core; no duplicates; sampled racks obey public unseen counts and seven-tile size; all eight world IDs are identical across root actions/arms; repeated fixed state/action/rack evaluations match exactly.
- Mechanism pass: treatment mean regret reduction is at least 1.0 point (`treatment-control <= -1.0`) and the game-cluster 95% bootstrap upper endpoint is below zero.
- Quality guardrails: candidate set size <=12; mean treatment regret <= control regret; no state has treatment regret more than 10 points above control; report selection overhead separately. These are diagnostic limits, not promotion criteria.
- A failed mechanism gate rejects this exact protected-core Pareto-fringe design. If the interval spans zero, call it inconclusive; do not tune descriptors, core width, or frontier ranking on these states. A pass only warrants a fresh-seed competitive screen with compute-matched search. It does not authorize production defaults, champion, rung, or strength claims.

## Source transfer and assumptions

- Gordon's GADDAG algorithm exhaustively enumerates legal Scrabble plays through bidirectional lexicon paths. M643 relies on that full legal set as its reference and changes only root selection; no code is copied. [Primary paper](https://ericsink.com/downloads/faster-scrabble-gordon.pdf).
- Chaslot et al.'s progressive unpruning starts with a heuristic-ranked subset and widens as search visits accrue; their Go experiments report higher playing level for MANGO. M643 adapts the preserve-core/release-fringe idea to a fixed 12-action shortlist and tests on a separate one-reply oracle. The source assumes its heuristic ranks useful early actions; M643's Pareto frontier is precisely the falsifiable replacement mechanism. [Primary paper](https://helios2.mi.parisdescartes.fr/~bouzy/publications/CWHUB-pMCTS-2007.pdf).
- Macondo documents generating all legal moves and sorting by equity, supporting the separation of legality generation from candidate truncation. [Project implementation note](https://domino14.github.io/macondo/howitworks.html).
- No third-party code is copied. Preserve source URLs and this preregistration in the implementation freeze.

## Resources and reproduction

Use only local seeds 64310001-64310064, rack-world seed derivations rooted at 64320001, and bootstrap seed 64350001. Hard limit: 1,800 seconds for state generation, complete reply enumeration, and analysis. At the first invariant error, timeout, or native panic, stop and preserve partial output; do not rerun or replace seeds. After freeze, reproduction runs the frozen state generator/cohort freeze, then the oracle runner, then the independent analyzer once.
