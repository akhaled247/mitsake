# M-278 — strategic action abstraction for Scrabble move search

Date: 2026-11-03. This survey follows the crushed EX-261 predictive bingo-threat screen. The next fresh seed block begins at `20265431`.

## External mechanism

Imperfect-information game solvers often compress large action spaces by representing actions with features, then constructing an abstraction that preserves useful strategic distinctions. Li, Fang, and Huang's [RL-CFR (ICML 2024)](https://proceedings.mlr.press/v235/li24t.html) describes dynamic action abstraction for extensive-form games: public states and feature-vector actions are used to guide which abstract actions enter the game tree. Zinkevich et al.'s [counterfactual regret minimization paper (NeurIPS 2007)](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf) describes hand-chosen and automated abstractions as a way to make very large imperfect-information games tractable. These methods motivate grouping strategically similar legal moves before allocating simulation work; this survey does not claim their learning algorithm transfers directly to Scrabble.

## Local boundary

- The current Rust depth-2 court forms a candidate list from the union of top equity and top score plays. It does not inspect a wider pool for strategic feature coverage.
- EX-233 progressive widening changed when roots from the existing list received visits. It produced an ambiguous 20-game exploration confirm (+16.95, 95% CI −33.07..+66.97); it did not construct action classes from a broader legal-move pool.
- EX-207 equity selection and sequential halving altered allocation/selection among existing candidates. EX-228/229 PUCT and budget correction, EX-260 UCB-V, and EX-237 RAVE address root allocation or backup, not feature-based action abstraction.
- EX-261's tactical extension is rejected after a crushed screen. EX-262 does not change its bingo trigger, opponent-rack model, evaluator, reply policy, rollout transition, or endgame threshold.

## Proposed mechanism

EX-262 tests deterministic strategic action abstraction. For every legal root play, the native search already computes immediate score and leave equity. Rank a broad candidate pool using the existing equity/score union with a fourfold discovery cap. Build a fixed feature vector from immediate score, equity, tiles played, word length, orientation, board anchor coordinates, and the remaining rack's 27 tile-count features. Scale each field by constants frozen in the preregistration. Select 24 distinct representatives: first include the top-equity and top-score actions, then repeatedly add the candidate with greatest minimum normalized Euclidean distance to the selected set, breaking ties by existing equity rank and stable placement identity. Search these representatives with the existing uniform allocator and 48 total trials.

The matched control uses the current equity-score union with `search_candidates=12`, producing its existing candidate set under the uniform allocator, and the same 48 trials and 6,000ms cap. Both arms use the same rollout, transition, opponent rack model, evaluator, objective, endgame threshold, and seed block protocol. Treatment and control have the same root count, requested trials, and decision-time ceiling. Candidate coverage, actual compute, cap hits, completed trials, and root visits are recorded to explain compute-for-strength differences.

This is a fixed, hand-designed abstraction adapted from feature-based action abstraction. It does not copy the RL-CFR learning procedure or code. The single primary intervention is the feature-based broad-pool abstraction before rollout search.

## Hypothesis and risks

The current equity-score union can spend its root slots on moves that are near-duplicates in strategic effect. A broader pool followed by feature-diverse representatives may preserve the high-equity and high-score anchors while covering distinct rack leaves and board placements. At the same 24-root, 48-trial, 6,000ms exploration budget, the treatment may choose stronger plays than the existing union. Risks are noisy distance scaling, poor representatives, low trials per root, and extra candidate ranking time. The preregistered deterministic feature scales and matched control make these falsifiable; no feature retuning follows panel outcomes.

## Provenance

Mechanism inspiration: Li, Fang, and Huang, “RL-CFR: Improving Action Abstraction for Imperfect Information Extensive-Form Games with Reinforcement Learning,” ICML 2024; and Zinkevich et al., “Regret Minimization in Games with Incomplete Information,” NeurIPS 2007. The Scrabble action features, greedy medoid rule, candidate cap, Rust/Python integration, and tests are original. No upstream code or game data is copied.
