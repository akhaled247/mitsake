# M1311: native-path depth-one rollout action ablation

**Status:** prospective bounded development strength screen. **Date:** 2026-12-22.

## Question and arms

Does the current native six-root, four-trial, depth-one rollout chooser select actions that earn more terminal match points than selecting static equity rank one on the same roots and same sampled rollout work?

- **Control:** shipped depth-one 6x4 SearchAgent, existing score-sacrifice guard and all production routing.
- **Treatment:** identical settings with `equity_lead_floor=1_000_000`, now passed through the native Rust chooser. Native search computes the same six-root rollout values and then forces equity rank one when rollout would choose a different root. Exact endgame and exchange routing remain fixed in both arms.

The treatment isolates the value of the chosen rollout action. It does not save computation or claim efficiency.

## Conditions and seeds

Use local Macondo Zig v1.0.8 `go auto`, `macondo-tf`, NWL23/WESPA, four SearchAgent and four SIU workers, 2,000 ms SIU movetime and SearchAgent total deadline, 20 ms reserve, cooperative move generation, native warm-up, and paired seat-swapped games preserving each engine's initial rack. Run a two-game-per-arm smoke cluster at reserved seed 20302956, then eight fresh main clusters 20302948-20302955 (16 games per arm). Both arms share the exact main block and order.

The smoke must pass exact policy/configuration checks, legal replay, deal/rack conservation and the 2,050 ms per-decision limit for both arms; on common public views, the forced-static treatment must select equity rank one while still using the native path. Freeze Python/Rust source, compiled extension, opponent binary and data, lexicon, KLV, dependencies, and absent official output paths before the main panel. Set the main row to `INVOKED_RETIRED` immediately before the first arm. Do not inspect official outcomes until both arms finish and both blind integrity audits pass. Any incomplete or clock-failing arm invalidates the block; no retries, resumes, replacement seeds, or outcome inspection.

## Measures and decision rule

Primary: rollout-minus-static mean match points within paired seed clusters (win 1, draw 0.5, loss 0), with a two-sided 95% paired-cluster bootstrap interval from 20,000 resamples (seed 13111001). Supporting: W/D/L, paired spread delta and CI, absolute spread, actual game-total SearchAgent and Macondo decision-wall time, clock compliance, and exact shared-public-state root action-change rate. At least eight exact shared public states are required to interpret the activation fraction.

Advance the hypothesis that rollout action choice helps only if the action-change fraction is at least 5%, rollout-minus-static mean match points are at least +0.05 with CI lower bound above zero, and mean rollout-minus-static spread is nonnegative. Otherwise close as no demonstrated advance or inconclusive based on the interval. The screen authorizes no default change or superiority claim; any confirmation uses new seeds and a separate preregistration.

## Rationale and limits

M1310 did not yield strength evidence: the rollout arm passed its clock audit, but the static arm used Python because `equity_lead_floor` disabled native routing and exceeded 2,050 ms three times. Its outcomes remain unanalyzed. M1311 passes the same threshold into Rust, restoring identical native execution. A bounded eight-cluster screen remains low-powered and is only a route decision.
