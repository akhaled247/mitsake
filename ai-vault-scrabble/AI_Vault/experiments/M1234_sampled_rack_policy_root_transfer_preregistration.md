# M1234 preregistration: transfer rack-conditioned MAGPIE policy to root choices

## Question

Does using M1233's fold-excluded MAGPIE bingo-conversion model to simulate MAGPIE replies change Mitsake root choices, and does the model-selected root improve held-out one-reply utility under that modeled policy versus the current maximum-score reply baseline?

## Fixed positions and candidate support

- Input M1089 trace and M1233 results; record hashes. Select exactly 12 Mitsake decisions whose immediately following completed decision is MAGPIE, with six early (`bag_count >45`) and six middle (`20 < bag_count <=45`) roots from 12 distinct source-seed clusters. Deterministic selector: scan sorted source seeds; first choose the earliest eligible early root for the first six seeds; then the earliest eligible middle root for the first six remaining seeds. Do not condition on game result or the subsequent MAGPIE action.
- At each root, generate all legal plays and freeze the four highest local `equity` actions; exact equity ties use `(score, tie_key)` order. Stop before any worlds if any root has fewer than four legal plays or the selector cannot find the preregistered 12 roots.
- For every held-out root position, load the M1233 `rack_conditioned` logistic model from the five-fold model whose training excluded that position's entire source-seed cluster. Never use a model trained on the evaluated cluster.

## Matched world and policy definitions

- Use 16 discovery and 64 disjoint held-out worlds per root. Each world partitions the root's public `unseen` multiset into one hidden MAGPIE rack and a uniformly shuffled bag order. For every root action, reuse the same hidden rack, bag order, and policy-choice uniform across both policies. Derive SHA-256 domain-separated seeds from M1234, root hash, split, and world index; do not reuse M1231 worlds.
- Apply each root play, refill from the common bag-order prefix, update the board/scores/bag, then generate MAGPIE's exact legal moves from the sampled rack. If no bingo exists, both reply policies choose the highest-score legal play. The control always chooses the highest-score legal play. Under the learned policy, compute M1233's conditional bingo probability from the post-root state, Mitsake post-refill rack, sampled MAGPIE rack, and generated action set; with a shared uniform draw, choose the highest-score bingo with probability `p`, otherwise the highest-score non-bingo. This within-class max-score tie policy is a frozen approximation because M1233 predicts bingo selection only.
- Evaluate a root action as `root score - selected MAGPIE reply score + existing local leave value`, exactly the legacy one-reply utility used by M1231. It omits longer continuation and is not win probability.
- Choose the control root by highest mean discovery utility under maximum-score replies. Choose the candidate root by highest mean discovery utility under the learned policy. Evaluate both chosen roots on the 64 held-out worlds under both policies.

## Primary gate and uncertainty

Primary: equal-position mean held-out utility difference **candidate root minus control root under the learned policy**, with a percentile bootstrap over the 12 independent source-seed root clusters (20,000 replicates, fixed recorded seed). Advance only if mean >0 and the 95% CI lower bound >0. Secondary: corresponding held-out difference under maximum-score replies, early/middle estimates, root-switch count, top-four legality, and runtime. No champion/default or strength claim is allowed from this frozen-position screen; a pass only justifies a fresh-seed external panel with game-total thinking-time accounting.

## Integrity and recovery

Persist progress after every complete root with positions, fold-model hashes, 16 discovery values, chosen root indexes, 64 held-out paired values, and input hashes. Store no sampled racks, board/action identities, or hidden tile data. Resume only complete progress rows that match preregistration, trace, model-results, runner, selected position, support, and world-count hashes exactly; preserve incompatible partial output and make no aggregate inference. Criteria and position selection are frozen before worlds.
