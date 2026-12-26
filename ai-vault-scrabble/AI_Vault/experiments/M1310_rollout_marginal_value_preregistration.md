# M1310: marginal competitive value of depth-one rollout choices

**Status:** prospective bounded development screen. **Date:** 2026-12-22.

## Question and arms

On the current pinned Macondo Zig v1.0.8 `go auto` opponent, do the move choices made by Mitsake's current depth-one rollout policy earn more match points than forcing the static equity rank-one action on the same admitted six roots?

- **Control:** current champion SearchAgent, 6 equity roots x 4 depth-one trials, existing score-sacrifice guard, uniform rack sampling, legacy transition/utility.
- **Ablation:** identical configuration with `equity_lead_floor=1000000`, which forces equity rank one whenever the rollout would choose another admitted root. Exact-endgame and exchange routing remain active in both arms.

The ablation still computes rollout values before forcing the equity choice. It isolates the contribution of the rollout-driven action choice and does not measure compute saved by removing rollout work.

## Conditions, seeds, and integrity

Use local CPU Macondo Zig v1.0.8 `go auto`, `macondo-tf`, NWL23/WESPA, four workers for each engine, and the same 2,000 ms per-decision clock with 20 ms reserve, cooperative move generation, and production native warm-up. Use paired seat-swapped games preserving each engine's initial rack. Smoke on one reserved cluster (20302935), then screen on eight fresh reserved clusters (20302936-20302943), 16 games per arm. Both arms use the same main block and order.

Before each invocation, verify source/runner/native/opponent/lexicon hashes and absent output paths. Independently audit both arms for exact configuration, complete paired games, legal replay, conserved rack/bag fingerprints, seat-swapped deal identity, and each decision at or below 2,050 ms. Do not inspect official outcomes until both arms finish and both outcome-excluding audits pass. An invoked failed block remains retired; no retries, resume, seed replacement, or interim outcome inspection.

## Outcomes and screen rule

Primary diagnostic: ablation-minus-control match points per paired seed cluster (win 1, draw 0.5, loss 0), with 20,000 paired-cluster bootstrap resamples and a two-sided 95% percentile interval. Report W/D/L, paired spread delta, per-arm absolute spread, actual game-total search and Macondo thinking time, search decision counts, and the fraction of search decisions where the ablation actually changes the selected action. Use bootstrap RNG seed 13101001.

This eight-cluster screen advances only if the action-change fraction is at least 5%, the control rollout has at least +0.05 mean match points over static, the control-minus-static 95% interval excludes zero, and mean control-minus-static spread is nonnegative. Otherwise close as no demonstrated rollout advantage or as inconclusive according to the estimate and interval. No result promotes a default or establishes superiority. Any later confirmation requires a new independent seed block and its own preregistration.

## Rationale and limitations

M1298 showed that extra search changes choices, while M1258 and M1295 did not show that broader/higher-cost search improved games. The existing `equity_lead_floor` mechanism permits an action-policy ablation without changing candidate admission or other dispatch. Eight clusters have limited power; a failed screen is not proof of noninferiority. Because both arms execute rollout computation, this experiment answers the value of the selected actions, not the value of saved clock time.
