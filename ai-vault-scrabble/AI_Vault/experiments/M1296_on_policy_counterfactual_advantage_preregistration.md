# M1296: fresh on-policy counterfactual advantage feasibility pilot

**Status:** prospective development-only falsification pilot. **Date:** 2026-12-22.

## Question

Can Mitsake's current policy generate useful, repeatable terminal W/D action-preference labels from its own public trajectory states at a local cost that justifies a small pairwise learner?

## Mechanism

On each fresh local trajectory, freeze the first public decision with 20-40 tiles in the bag where current SearchAgent 6x4 chooses a legal play distinct from the legal maximum-immediate-score play. Compare these two fixed roots under the same four independently sampled hidden rack/bag worlds and two continuation policies: native max-score/leave greedy, and current depth-1 SearchAgent with 6 roots x 12 trials and 200 ms decision cap. Each continuation controls both players from the post-root state through terminal WESPA scoring. Each actor sees only its public view. The root alternatives and state are chosen without terminal outcomes or hidden information.

## Development cohort and one-shot rules

Generate self-play trajectories with current SearchAgent 6x4 on fresh local game seeds 12960001-12960016, both seats, NWL23/WESPA. Keep at most the first eligible view per seed, in seed order, and stop after eight eligible views or all 16 seeds. A separate smoke uses local development seeds 12960991-12961006 and is excluded from the pilot. These are local development seeds, not official benchmark seeds. Never use M1295 panel states or results. Freeze actor public views, selected actions, code and environment before hidden-world rollout. No promotion, strength claim, default change, or official seed reservation is allowed from this pilot. All data is exploratory and must be kept separate from any later confirmation.

## Pairing and integrity

For each selected view, sample four independent legal hidden assignments from its public unseen multiset. Within each world, use the identical opponent rack and bag order for both root actions and both continuation policies. Use deterministic policy-specific random streams derived from the world ID. Replay every action to terminal, record actor-perspective W/D utility, spread, decision count and wall time, and persist no true hidden rack or ordered bag. Reject the full pilot if any row has illegal actions, inventory mismatch, nonterminal cutoff, hidden-state leakage, incomplete paired cells, or nondeterministic replay.

## Prospective go/no-go for collecting a learner dataset

The pilot only justifies collecting a larger disjoint training set if it produces at least six eligible public views, every view has four complete paired worlds under both continuations, at least four views have a nonzero mean root-action W/D difference under both policies, and continuation-policy signs agree on at least 75% of views where both estimates are nonzero. Also report agreement on ties, paired spread differences, total local generation/rollout wall, and inference/action coverage. If any gate fails, close the learner route without fitting a model. Passing is only label-feasibility evidence, not an engine-strength result.

## Rationale and prior evidence

M1295 rejected the exact E4+S8 budget96 package on current Macondo: MP delta -0.0875 with broad cluster CI, at 9.34x champion Mitsake game-total time, and with 1,716 fallbacks/70 caps. M1106's four archived equity-vs-max-score views showed root-action effects changed sign across continuation policies. M1296 uses fresh current-policy states, action choices, independent hidden worlds, and a preregistered cross-policy stability criterion. It is grounded in differential rollout-policy training (Bertsekas, 1997) and on-policy state-distribution concerns in no-regret imitation learning (Ross, Gordon & Bagnell, 2011); neither source establishes Scrabble transfer or strength. [Bertsekas paper](https://web.mit.edu/dimitrib/www/Diftrain.pdf); [Ross et al., PMLR](https://proceedings.mlr.press/v15/ross11a.html).
