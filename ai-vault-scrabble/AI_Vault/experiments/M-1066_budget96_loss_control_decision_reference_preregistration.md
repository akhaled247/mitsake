# M1066 preregistration: budget96 loss/control action regret

## Frozen cohort and question
Reuse the seven public pre-move views already frozen before M1063 value analysis (`M-1063_budget96_clock_replay_freeze.json`): one near-tied candidate-loss view per early/mid/late phase, one non-loss control per phase, and the verified +183 clock-forfeit view. No new positions are selected after search. Question: in these turns, are stronger alternatives missing from the 4-equity/8-score admitted root set, or admitted but misranked by the live eight-trial depth-2 search?

## Frozen candidate set and reference
For each frozen view, run the current native E4+S8 budget96 config once (12 roots, 8 requested trials, 1200 ms cap, no deadline variant) with decision trace. Candidate set is the exact roots actually admitted, plus the archived M1062 action if legal, plus the highest-equity and highest-immediate-score legal actions outside the admitted set. Deduplicate. This bounds the check while probing both omission channels. Freeze selected action IDs before world sampling.

Evaluate every candidate over 32 independent opponent-rack worlds per position. Actions share the exact same sampled opponent rack and future draw RNG within a world. Reference is one complete depth-2 max-score continuation (`_depth2_trial_value`) per action/world; discard no completed trial and stop the run if any action is incomplete. Report paired utility deltas with 95% percentile bootstrap intervals (10,000 resamples, fixed per-position seeds). Also report live search means/visits. Classify omission only when an outside-root candidate beats the best admitted candidate; classify ranking divergence only when a better-reference action was admitted but live search did not choose it. These are local model-based regret diagnostics, not win-rate estimates.

No default changes, games, new match seeds or M1038 changes in this diagnostic. Preserve M1063/M1064 seed dispositions. The follow-up playable change must be supported by localized regret and screened on a separate disjoint public-view set before any new clocked match.
