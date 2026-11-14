# M-400 fresh two-finalist analysis ? invalid candidate-pool integrity

## Disposition

The fresh 40-game M-400 observation cohort completed under the frozen watchdog in 8,209 seconds. M-310 passed 40/40 games, with zero exclusions or privacy violations and 469 unseen-multiset checks.

The frozen analysis attempted all 40 eligible roots: 37 completed, two hit the 120-second cap and were reaped within 0.005 seconds, and one failed an integrity check. At root attempt 33, root attempt 33 had only 32 legal candidates in the ranked pool (the position contained 32 legal candidates total). A post-failure candidate-generation-only diagnostic confirmed native/Python ordering parity, uniqueness, and the narrow12 prefix; the failure was the frozen requirement for exactly 48 candidates. No evaluator calls occurred on that root. There were no retries.

The preregistered protocol invalidates the entire analysis on any candidate parity/legality or exact-prefix failure. The final output therefore has **no primary regret estimate or confidence interval**. Per-root descriptives in the raw JSON are not valid experiment results and must not be used to claim a signal.

## Interpretation and follow-up

This is an implementation/candidate-pool integrity failure, not evidence for or against the M-400 allocation hypothesis, and not playing-strength evidence. The failed root is selected by the frozen public-root rule; no panel outcomes or hidden information were used. The M-400 cohort is consumed.

Next, the post-failure public-state diagnostic isolated the cause as candidate-pool truncation at 32 moves, not native/Python ordering. Record the finding and make future protocols accept the actual candidate count, with a preregistered minimum pool size. Any repaired algorithm comparison needs a new preregistration and fresh positions; do not retry this cohort or bypass the frozen prefix check.

## Artifacts

- M-400 preregistration and precollection implementation freeze
- M-400 observation trace, panel, watchdog progress and M-310 audit
- Post-M310 analysis input freeze
- Root-level analysis progress and 37 successful numeric summaries/events
- Invalid raw result JSON and analysis manifest

Hashes are in `M-400_analysis_manifest.json`. No champion/default change or promotion.
