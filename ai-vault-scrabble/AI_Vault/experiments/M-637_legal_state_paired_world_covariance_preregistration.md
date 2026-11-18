# M637 preregistration: legal-state paired-world covariance and marginal audit

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (family streak 2 after M636). **Class:** legal-state sampling-mechanism diagnostic. No strength claim.

## Hypothesis

For a fixed Scrabble public position and root action, evaluating the existing depth-2 return function under a uniformly sampled opponent rack and seeded legal refill has the same marginal distribution whether the world is sampled independently per action or reused across actions. The paired return covariance may reduce or increase the variance of root-action differences. M637 measures the sign and magnitude of that variance change on fresh reachable positions before any shared-world logic is added to production search.

## State cohort

- Generate fresh local self-play games under the M621 four-policy portfolio (`greedy`, `score_top4`, `short_shed_to_10`, `minimum_shed`) with `policy_index=(seed-63710001) mod 4`. Use exactly 32 game seeds, 63710001-63710032; no Macondo helper or M635/M636 game states.
- From each game, select at most the first eligible public decision in each phase: high bag `10-30`, low bag `1-9`. Require at least eight prior game turns, a seven-tile root rack, and 4-12 legal play moves. Freeze the four plays with greatest static equity `equity(board,rack,move,lexicon)`; ties use the existing deterministic move tie key. A game may contribute at most two states. Store only public data (board, acting rack, unseen multiset, bag/rack sizes, scores, phase, state identity, and four frozen root move identities); never store either actual hidden rack or the bag order.
- Before any diagnostic values are evaluated, require at least 12 states from at least 8 distinct games, including at least 5 states in each phase. If coverage misses, stop as cohort-infeasible; do not evaluate a reduced or replacement cohort.
- Freeze the selected public states, root move set, policy/state-generator sources, lexicon, native extension, trial runner, and all settings before the first diagnostic value call.

## Paired and independent evaluations

- For each frozen state, retain the four highest-ranked legal plays under the unchanged static-equity ordering. For each of 32 world IDs, draw an opponent rack without replacement from the public `unseen` multiset using a fixed deterministic seed. Verify length and tile-count legality.
- **Paired arm:** evaluate each of the four root moves through the existing Rust `diagnostic_depth2_trial_value` API with the same sampled opponent rack and identical RNG state/seed for the legal-state transition. Each call starts from the same frozen public view. Record every return, world ID, rack multiset hash, move identity, and evaluator seed.
- **Independent arm:** for each root move and world ID, sample the opponent rack and evaluator seed independently from the identical public unseen distribution and generation functions. This supplies per-action return variance under the same marginals without cross-action coupling.
- Use 32 worlds per state/arm/action, equal call counts, fixed PRNG mappings: rack-sample seed `63720001 + state_index*1000 + world_id*10 + arm_index` for independent worlds and arm index 0 for the shared rack; evaluator seed `63740001 + state_index*1000 + world_id*10 + arm_index` under the same arm-index convention. Paired arm reuses the exact rack/evaluator seed across the four moves; independent arm uses arm indices 1-4. Fix move ordering and lowest-index tie-breaking. Hard cap: 1,200 seconds. Stop at the first invariant failure, native panic, or timeout; preserve partial artifacts and do not replace states/seeds.

## Correctness and measurements

Correctness is a hard gate: every stored root action must replay as legal in its frozen public view; each sampled opponent rack must be a legal multiset of the public unseen tiles; repeated `(state, move, rack, evaluator-seed)` calls must return exactly the same value; paired actions must carry identical world/rack/evaluator-seed identities; independent-arm world IDs must be distinct across actions; and no actual hidden rack/bag label may appear in serialized input or artifacts.

Primary mechanism metric: for each state and each of the six root-action pairs, estimate the variance of the paired per-world return difference, divided by the independent variance estimate `Var(X_i)+Var(X_j)`. Summarize state-level median ratios and the equal-weight state median; obtain a 95% percentile bootstrap interval from 20,000 resamples of whole source games using fixed bootstrap seed 63750001, not individual worlds. Also report the full 4x4 paired covariance matrix, action-pair ratios, high/low phase, static rank, and the preregistered M636-anomaly split between top-two and lower-ranked pairs.

The transfer signal passes only if at least 60% of state groups have median pairwise variance ratio <1.0 and the game-cluster 95% bootstrap upper endpoint for the overall median ratio is below 1.0. A coupling correctness failure invalidates the experiment regardless of apparent covariance. If fewer than half of state groups have any positive covariance among the four roots, classify the M636 positive-covariance transfer as unsupported in this sampled state population. Other results are inconclusive/mechanism-descriptive; there is no strength or move-quality gate.

## Resource, provenance, and stop rules

Reserve only local state-generation/simulation seeds listed above; no official Macondo seed is consumed. No panel, opponent score, rack label, M635 partial stream, or M636 synthetic replicate is an input. Do not change state eligibility, candidate count, worlds per action, confidence method, or gates after inspection. No production code/default/champion/promotion change is authorized. External mechanism provenance is Xie, Frazier & Chick (2016), DOI `10.1287/opre.2016.1480`; no source code is copied.

Before the implementation freeze, run one excluded API smoke on a public view from seed 63709999: verify two generated root moves are legal and repeat one fixed rack/seed diagnostic call bitwise-identically. This seed is outside the registered cohort; the smoke is not an M637 state or result and cannot be used to change any eligibility or statistical criterion.

The runner must provide staged commands: collect public states; freeze the cohort and implementation; evaluate once; independently analyze; audit all hashes and hidden-information invariants. Reproduction commands and hashes belong in the result record.
