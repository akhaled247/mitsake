# M1315: fresh replication of rollout marginal value

**Status:** prospectively registered 32-cluster paired strength screen. **Date:** 2026-12-22.

## Question and frozen arms

Does the current native depth-one 6-root × 4-trial rollout chooser earn more terminal match points than static equity rank one against pinned Macondo Zig v1.0.8, with the same roots, rollout work, routing and clocks?

- Rollout: current production SearchAgent, guard enabled.
- Static: identical configuration with `equity_lead_floor=1_000_000`, passed into the native chooser. It still performs the same 6×4 rollout work; this tests action value, not compute savings.

Both arms use NWL23/WESPA, `go auto` / `macondo-tf`, four workers each, 2,000 ms requested decision clocks, 20 ms reserve, cooperative move generation, native warm-up, paired seat-swapped games and preserved initial racks. Record actual game-total decision time for both engines.

## Seeds and execution

Use smoke cluster seed **20302989** first. If both arms pass the registered smoke gates, freeze all source, compiled extension, opponent, data and dependencies, then invoke rollout and static once each on the identical fresh main block **20302957–20302988** (32 clusters, 64 games per arm). Check all paths absent before invocation. Mark the main block `INVOKED_RETIRED` immediately before launching the first arm. Do not inspect outcomes until both arms complete and independent outcome-blind legal, pairing, configuration and clock audits pass. Any incomplete or invalid arm retires the full block; do not retry, replace or inspect outcomes.

Smoke gates: both arms complete two seat-swapped games; independent audit confirms legality, matched deals, exact policy/routing, native calls and no decision over 2,050 ms; at least four exact shared public SearchAgent states and static rank-one behavior on treatment choices. Smoke is feasibility only.

## Analysis and prospective rule

Primary: rollout-minus-static paired-cluster mean match points (win 1, draw 0.5, loss 0), with two-sided 95% paired-cluster bootstrap CI, 20,000 resamples, fixed seed **13151001**. Supporting measures: W/D/L, mean paired spread and CI, absolute spread, shared-state action change, exact clock compliance and actual total decision wall time by engine and arm.

Advance the marginal-rollout hypothesis only if action change is at least 5%, mean match-point gain is at least +0.05 per cluster, the 95% CI lower bound is above zero, mean spread gain is nonnegative, both independent audits pass, and no decision exceeds 2,050 ms. Otherwise report the result as inconclusive or no advance according to its interval. This screen does not change champion defaults or establish superiority over Macondo. Any such claim or adoption requires a separate preregistration and fresh seeds.

## Rationale and limits

M1311 used the same arms and contract on eight clusters and found rollout-minus-static +0.25 match points/cluster, 95% CI [-0.0625,+0.5625], +26.44 spread, 16/43 changed actions and valid clocks; it was inconclusive. M1315 is an independent fresh-seed replication with four times as many clusters. M1312's coefficient grid did not activate after the guard; M1314 found no W/D signal in its low-information terminal cohort. Neither duplicates this actual-game comparison. The independent clusters are seed pairs; game records within a cluster are not treated as independent.
