# M1322: opt-in sole-feasible skip, fair-clock Macondo panel

**Status:** prospective 16-cluster paired performance/safety screen. It does not authorize a champion default change or a strength-superiority claim.

## Question and arms

Does the opt-in native sole-feasible-root skip reduce actual Mitsake game-total decision time while preserving competitive outcomes against pinned Macondo Zig v1.0.8 `go auto` under the same 2,000ms per-decision clock?

- **Control:** native SearchAgent 6 candidates × 4 trials, depth 1, equity pool, current hard score guard; `skip_sole_feasible_guarded_rollout=false`.
- **Candidate:** identical configuration, clock, native route, worker counts, opponent, rules and lexicon; only the skip flag is `true`.
- NWL23/WESPA, seat-swapped games, Macondo `macondo-tf` with four workers, Mitsake four workers, 2,000ms requested decision clocks and 2,050ms audited maximum. The candidate stays opt-in for the entire panel.

## Seeds and execution

- Smoke: one paired cluster, seeds 20303009, two seat-swapped games/arm. Audit legality, configuration/flag, matched deals, native call counts and <=2,050ms decisions before main invocation.
- Main: 16 fresh paired clusters, seeds 20302993–20303008, 32 seat-swapped games/arm. Reserve both exact blocks before invoking any game. Mark each block `INVOKED_RETIRED` immediately before its first arm. Run control and candidate once each; no retries, replacements, or between-arm outcome inspection. Consume the main block only after both arms, blind audits, analysis and summary succeed; otherwise retain the invoked-retired disposition.
- Refuse any existing M1322 output. Freeze source, compiled extension, pinned Macondo, lexicon, configuration and dependencies. Save durable progress/turn records and independently replay both arms without outcomes before opening results.

## Measures and fixed gates

Primary engineering measure: per-seed-cluster candidate-minus-control sum of Mitsake decision wall milliseconds across both seat-swapped games; report mean and two-sided 95% paired-cluster bootstrap CI (20,000 resamples, seed 132201). Also report raw game-total wall sums, mean time/game, Macondo time, exact shared-state moves/actions, skip activation, completed simulations, W/D/L, paired match points and spread. Protocol addendum before main invocation: turn records persist each SearchAgent call's `search_completed_simulations`; report zero-simulation candidate calls as activation telemetry, with exact paired support also requiring the identical public state to have 24 completed control simulations. This adds measurement only and leaves the registered arms and decision gates unchanged.

Continue the opt-in performance route only if both blind audits pass, no decision exceeds 2,050ms, candidate game-total SearchAgent time is at least 10% lower with bootstrap CI upper bound below zero, and candidate-minus-control mean match points and mean spread are both nonnegative. These are a small screen for this opt-in engineering change, not proof of equal strength or superiority. If any bar fails, close/revert the opt-in code; never alter bars after results. A default change would require a separate adoption registration on fresh seeds.

## Integrity

Use exact shared seed blocks and identical opponent/rules/resources. Do not infer strength from time savings, a single opponent, or spread alone. Do not inspect outcomes until both arms and both independent audits pass. Preserve all incomplete-run records and seed dispositions. No restricted KLV2 content leaves this local workspace.
