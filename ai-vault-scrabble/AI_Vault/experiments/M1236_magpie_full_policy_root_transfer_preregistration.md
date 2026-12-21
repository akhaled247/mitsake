# M1236 preregistration: transfer full MAGPIE action model to root choice

## Question and fixed cohort

Does M1235's cluster-excluded full-action choice model improve Mitsake's root choice under matched sampled MAGPIE racks, versus max-score MAGPIE replies? Reuse M1234's deterministic 12-position selector (six early, six middle, 12 distinct M1089 clusters), four highest local-equity legal root actions, and root-level one-reply utility. Root positions/support are selected without game results or MAGPIE's subsequent logged action. For each root, use only the M1235 fold model whose training excluded its entire source-seed cluster. Verify M1235 trace/lexicon provenance and native-versus-Python exact legal root-action parity before worlds.

## Reply policies and matched worlds

Use 16 discovery and 64 disjoint held-out worlds per root; derive domain-separated M1236 SHA-256 seeds from root hash, split, and world index. A world partitions the public unseen multiset into the MAGPIE rack and shuffled bag order. For every root action, share hidden rack, bag order, and reply-choice uniform. Apply/refill the root move, generate exact MAGPIE replies with the native generator, and form the M1235 action features: score/100, remaining-rack KLV2 leave/20, tiles played/7, and bingo indicator. The learned policy applies the M1235 fold-excluded conditional-logit coefficients/scales and samples from its exact softmax using the shared uniform. Control selects max immediate reply score, ties by `(score,tie_key)`. Evaluate `root score - reply score + existing local leave value`; this is a one-reply utility proxy, not win probability.

Choose the control root by mean discovery utility under max-score replies; choose the candidate root by mean discovery utility under the learned full-action policy. Evaluate both choices on held-out worlds under both policies. The candidate model's sampled action is used independently for each root candidate, with a common uniform per world.

## Gate and integrity

Primary: equal-position held-out candidate-minus-control utility under the learned policy; 20,000-replicate percentile bootstrap over 12 source-seed clusters, seed `12360001`. Advance only if mean and CI lower bound are both strictly positive. Secondary: max-score-policy difference, early/middle results, root-switch count, native/Python legal-set parity, and end-to-end runtime. Persist discovery action means, chosen indexes, fold-model hashes, support hashes, and all 64 held-out paired values. Do not persist sampled racks, board/action identities, or hidden tile data. Resume only exact-provenance complete rows. No production/default or strength claim from this frozen-position screen.
