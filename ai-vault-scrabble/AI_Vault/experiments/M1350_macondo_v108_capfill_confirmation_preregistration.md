# M1350 preregistration — cap-fill package against Macondo Zig v1.0.8

## Question

Does the previously rung-13-clearing `equity4_score8_capfill` package beat both its EX-182 `equity_score_union` control and locally available Macondo Zig v1.0.8 `go auto` under matched game clocks? M598 showed an absolute spread win against Macondo v0.13.9 but its candidate-minus-union interval crossed zero. Macondo v1.0.8 is the strongest locally installed accessible Macondo configuration; this fresh test checks external transfer and policy value on the current local benchmark. No candidate is promoted by this panel.

## Arms and matched resources

Both arms use Rust SearchAgent, depth 2, 12 candidates, eight base trials, 1,200 ms depth-2 cap, spread objective, legacy transition and utility, uniform rack sampling/allocation/opponent-rack model, max-score replies, exact threshold 6, flat clock policy, current score guard, four SearchAgent workers, 2,000 ms total decision deadline, 20 ms reserve, and cooperative move generation.

- Control candidate pool: `equity_score_union`.
- Treatment candidate pool: `equity4_score8_capfill`.
- Opponent in both arms: pinned local Macondo Zig v1.0.8 `go auto`, `macondo-tf`, NWL23, four SIU threads, one ONNX thread, 2,000 ms move time.

Games use NWL23/WESPA. Each seed cluster has two seat-swapped games with preserved initial agent racks. Both arms use the same clusters and rules. Record actual SearchAgent and Macondo decision wall by game and total game time. The match-point contrast is primary; spread diagnoses performance and supplies the established EX-182 bar.

## Seeds and execution

- Smoke: cluster seed **20303051**, two seat-swapped games per arm. Feasibility and blind integrity only; no outcome analysis.
- Main: **32 fresh clusters, seeds 20303052–20303083**, 64 seat-swapped games per arm.

Freeze this preregistration, runner/auditor, Python/Rust sources, loaded native extension, local NWL23 assets, Macondo executable/model/data and runtime before smoke. Run both smoke arms once, then independently audit exact seed pairing, deal, legal replay, configuration and the strict 2,050 ms decision ceiling without examining outcomes. If smoke fails, do not run main. After a passing smoke, mark its seed consumed and mark the entire main block `INVOKED_RETIRED` immediately before launching the control arm. Run control then treatment exactly once; do not inspect either outcome before both finish and both independent audits pass. No retries, replacements, partial-result analysis, or seed reuse. Combined main wall cap: eight hours.

## Analysis and fixed gates

Aggregate each pair of seat-swapped games as one independent seed cluster. Use 20,000 paired cluster bootstrap resamples with seed **13500001**. Report arm W/D/L, match points, per-game and per-cluster spread, cluster-bootstrap 95% intervals, paired candidate-minus-control match points and spread, exact action/policy configuration, and actual game-total decision time.

Advance the package to adoption review only if all integrity checks pass, its absolute mean spread versus Macondo is at least +8 with cluster 95% lower bound above zero, candidate-minus-control mean match-point gain is at least +0.05 per cluster with lower bound above zero, and candidate-minus-control mean spread is at least +8 with lower bound above zero. Otherwise close with no adoption/default change. These rules are fixed before any M1350 game and cannot be adjusted after results.

## Integrity and scope

M1350 is a new external panel, not a continuation or pooling of M598/M1315. Keep all NWL23 data local. Persist panel, progress, turn telemetry, blind audit and summary. Any incomplete/invalid arm retires the main block and prohibits strength analysis. The run makes no claims about inaccessible Macondo versions, MAGPIE, Quackle or Elite.
