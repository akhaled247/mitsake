# M1125 common-world extra-trial under a fixed decision clock

Registered 2026-12-19 before sampling the cohort. Seedless archived-public-view diagnostic; no new games, official match seeds, cloud transfer, or champion-default change.

## Hypothesis

M1124's direct native common-rack implementation reduced equal-work depth-one wall time to 0.8104× control but changed only one of eight actions, making the registered cluster-level positive-W-D gate impossible. Spend part of the saved sampling cost on one extra paired trial per root. Under the same 1,200 ms end-to-end decision deadline, compare control six roots × four independent trials against treatment six identical roots × five common-world trials. The treatment uses 25% more root evaluations; it is useful only if the total wall remains within the fixed clock and independent complete-game outcomes improve.

## Cohort and freeze

Use one early champion-search public view from each of eight unexposed clusters. From M1099 select seeds 20301837, 20301844, 20301845, 20301846; from M1115 select seeds 20301855–20301858. For each cluster select the earliest chronological champion `search` decision at `turn_index <= 3`. These clusters were not used in M1103/M1106/M1123/M1124. Freeze public view, exact six native equity-ranked roots, selected actions, completed work, timing, source hashes and lexicon before generating any holdout worlds. Search seeds are `11250001 + cluster ordinal`.

Control is the current native depth-one sampler, four independent opponent racks per root. Treatment is the direct native common-rack implementation, five shared opponent racks across all six roots. Same move generator, candidate list, reply generator, utility, clock, lexicon and one worker. Any incomplete trial, timeout, fallback, root mismatch, illegal action, or nonterminal holdout is an integrity failure; do not replace a view/world.

After action freeze, generate 64 independent hidden rack/bag worlds per view, not used in action selection. Pair each world across the two frozen root actions. Finish both games with the unchanged champion continuation and identical deterministic continuation seeds. Persist every paired game's W-D-L, spread, complete charged decision wall and a digest of its public trace.

The continuation is the M1099 champion depth-one configuration: both players use six roots × four trials, depth one, exact endgame enabled, and no additional rollout mode or allocator. Charge every actual decision wall from the frozen root through terminal; use the same engine for both sides in each continuation. Do not substitute M1106's 6×12@200ms diagnostic continuation.

## Gates

Before holdout, require all eight views, six identical roots/view, 24 completed control evaluations and 30 treatment evaluations per view, no cap/fallback, both actions legal, treatment/control search-wall geometric mean ratio <=1.05, and treatment changes at least 4/8 selected actions. The action-change minimum prevents spending on a full-game outcome screen whose eight-cluster bootstrap cannot resolve a positive effect.

Advance only if all integrity gates pass, full-game paired match-point delta is >=+0.025 with 20,000-replicate seed-cluster bootstrap 95% lower bound >0, and mean spread delta is nonnegative. These are development bars only. A pass authorizes a separately preregistered fresh external panel, not champion adoption. On any failed gate, keep defaults unchanged and do not retune on these eight clusters.

## Implementation boundary

Use the direct native `pair_trial_samples` depth-one path added in M1124. No source or parameter changes are permitted after action freeze. Preserve all other dirty worktree changes. Run focused Python checks and Rust native tests before the cohort screen; run the route-required full suite only before retention/commit/promotion.

## Pre-holdout implementation detail amendment — 2026-12-19

The first draft runner reused M1106's fixed-action helper, whose continuation was six roots × twelve trials with a 200 ms decision deadline. That is not the registered current-champion continuation. No M1125 view/action or holdout world had been sampled when this was detected. The runner is amended to execute the champion's six × four depth-one configuration directly for both players. All cohort, trial, clock, world, and advancement gates above remain unchanged.
