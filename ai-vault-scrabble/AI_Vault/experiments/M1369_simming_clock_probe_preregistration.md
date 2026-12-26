# M1369 preregistration — bounded SIMMING clock feasibility

**Scope: development-only mechanism screen.** This does not use official match seeds, compare game strength, or inspect M1368 game outcomes. It tests whether Macondo v1.0.8's pinned SIMMING policy can return legal moves under a real host-enforced decision cap when its rollout-count cap is reduced.

## Frozen probe

- Macondo module and binary: v1.0.8, local NWL23, English, standard board, one engine thread.
- Player policy: `auto sim 1 endgame 1 peg 1`, `bestcap 10000`, `SimStopCap=100` rollouts. M1368 established that `SimStopCap=2000` is a rollout cap and the automatic runner gives `go turn` a one-hour host limit.
- A direct SIU caller uses `Engine.Search` with a 1,900ms limit and 50ms `StopGrace`, which sends `stop` at 1,950ms and allows at most another 50ms for a response. Any timeout or missing/illegal action is a failed turn; no outcome fallback is counted as success.
- One deterministic seed (13690001), one newly generated Macondo self-play trajectory, at most 40 plies. Record every requested/completed turn wall and stop at the first failure or natural game end. Do not calculate final scores or W/D/L.

## Feasibility gate

Pass only if all requested turns return a move that Macondo parses as legal and every observed turn wall is <=2,050ms. Passing supports only a fresh prospectively registered fair-clock panel using this explicitly budgeted SIMMING configuration; it cannot clear the standard 2,000-rollout SIMMING rung. No source/default or champion change follows.

Artifacts: `M1369_simming_clock_probe/main.go`, `M1369_simming_clock_probe.json`, and closeout.
