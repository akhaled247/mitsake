# M1224 equal-clock paired sampling plus parallel inner movegen

**Class:** frozen-position, equal-wall decision-quality diagnostic. No match seeds, games, or strength claim. Preregistered after M1222/M1223 smoke evidence and before fixture generation or decisions on M1224 seeds.

## Hypothesis

At the same 6000ms decision budget, common trial racks plus native partial opponent-rack draws and parallel inner reply movegen complete more full depth-2 work than the serial independent-rack control and improve the chosen action under a common held-out legacy depth-2 oracle. M-1005 and M-1016 independently support the components. M1222/M1223 show that the union root count can exceed requested `candidates=12` and can exhaust a 6s cap before fixed work completes; those routes stopped before quality evaluation. M1224 measures the package at equal clock and treats ordinary cap/fallback telemetry as outcomes, not integrity failures.

## Frozen route

Smoke seed `12240001`; 12 fixtures `12240007, 12240017, ..., 12240117` (step 10), each four deterministic greedy plies. Bag must be at least seven. Exact numeric-token scan found no collision at registration. These are local fixture seeds, not benchmark match seeds. M1222/M1223 seeds remain excluded.

Both arms use Rust SearchAgent, `candidates=12`, `trials=64`, 6000ms cap, `equity_score_union`, score inner eval, spread objective, legacy transition, max-score replies, uniform depth-2 allocation, exact endgame threshold 6, one root worker, same view and search seed. Control has serial movegen and independent full-shuffle racks. Treatment enables `pair_trial_samples`, `search_native_partial_opponent_rack`, and `search_depth2_parallel_inner_movegen`. No other feature changes.

The requested top-12 equity and top-12 score lists are deduplicated; the resulting union may exceed 12. Measure its actual cardinality and digest on every view. Require identical nonempty root sets (1-32 roots) across all repeated runs and both arms. The decision cap is shared; cap hits and depth-1 fallbacks are measured and are permitted as normal clocked behavior. Both repeated arm actions must be legal and identical. Smoke must activate all treatment flags and return legal repeatable actions with decision wall at most 6.25s before the 12-position screen starts.

## Outcome and gates

On each screen position, evaluate each arm's selected move over the same 32 unseen opponent-rack holdouts using the existing legacy depth-2 trial-value oracle on the same union roots. Regret is best root mean minus selected-root mean. Primary local effect is control regret minus treatment regret, position-bootstrap 95% percentile interval (10,000 resamples). Record early/middle means (first/last six positions), action changes, root count, full trials, fallbacks, cap hits, wall and process CPU. Randomize arm order by alternating control-first and treatment-first across the fixed position order; repeated calls per arm use the same seed.

Advance only if all action/root legality and repeatability gates pass, at least 3/12 actions change, mean held-out regret reduction is at least 0.50 points/view with position-bootstrap lower bound above zero, both phase means are nonnegative, treatment completes at least 1.50x control full depth-2 trials per wall-second in aggregate, and p90 end-to-end arm wall is at most 6.25s. Report cap/fallback counts without filtering positions. These are local proxy and efficiency criteria, not win-rate evidence. Passing authorizes a new preregistered fresh-seed Macondo/serious-opponent comparison; it cannot change a default.

Any smoke failure stops before screen. Any screen gate failure closes this coupled package. No tuning or threshold change on this fixture block. Persist each position before continuing; an incomplete run remains an integrity stop, not partial success.
