# M1293 E4+S8 budget96 current-clock feasibility

**Status:** seedless computational falsification only. **Date:** 2026-12-21.

## Hypothesis

The historical `equity4_score8_budget96` package can complete its intended 12-root x 8 depth-2 trial work in the current production 2,000 ms decision clock while playing the pinned Macondo Zig v1.0.8 `go auto` opponent. If not, do not spend fresh official seeds on another panel. Prior evidence is mixed: M1060 was a 9-1 ten-game local result at much higher realized time; M1076 lost paired match points (-0.125, 95% cluster-bootstrap CI [-0.300,+0.050]) vs Macondo v0.13.9 Level5; M1258's 6x64 depth-1 arm used roughly 12x time without improving its 38-42 record vs Macondo v1.0.8. This feasibility test cannot establish strength.

## Frozen smoke

Run one control and one candidate full game on the same seedless deal with seat 0/1 swapped. Both use pinned Macondo Zig v1.0.8 `go auto`, NWL23/WESPA, four workers, and 2,000 ms actor decision clocks. Control: 6x4 depth-1 equity. Candidate: 12 roots, 8 trials, depth 2, `equity4_score8_budget96`, 1,200 ms depth-2 rollout cap, 2,000 ms cooperative deadline and 20 ms reserve. Exact endgame is enabled identically with threshold 6. Search and opponent game-total decision times are measured.

Record only legal public action telemetry, full-search requested/completed/fallback work counters, cap hits, decision/game-total time, and terminal completion. Do not emit or inspect W/D/L, score, spread, or paired outcome. Independently replay every action and initial deal. Verify root count, completed depth-2 trials, fallback, cap, deadline, and fallback provenance on each SearchAgent decision.

## Falsification and continuation

Feasibility fails if any illegal move, any SearchAgent decision exceeds 2,050 ms, any candidate depth-2 cap hit or depth-1 fallback occurs, or the candidate fails to activate at least two distinct roots and complete at least 48 full depth-2 trials on each of its game decisions. Failure closes this package for the current 2,000 ms profile. Passing only permits a separately preregistered small current-opponent game screen on fresh reserved official clusters; smoke outcomes remain unopened and cannot count as strength evidence.

## Provenance and limits

This exact candidate pool and adaptive budget path already exist in Mitsake source and historical M595/M1060/M1076 work. M1293 changes no engine code and tests only whether it remains computationally feasible under current production clocking. The two-game smoke is a single deal, not an independent strength sample. It cannot overturn M1076 or support an adoption decision.
