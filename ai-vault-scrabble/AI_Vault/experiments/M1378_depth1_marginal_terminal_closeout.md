# M1378 closeout — depth-1 rollout marginal terminal screen

## Result

The outcome-blind action/cost phase completed on 32 independent source-seed clusters selected from public M1350 views, balanced 16 at bag 15–30 and 16 at bag 31–60. Depth-1 6×4 changed 6/32 actions (2/16 lower bag phase, 4/16 higher bag phase). All 768 configured depth-1 trial slots completed. Root latency mean/p50/p95 was 120.8/104.0/218.1 ms. Projected game-total chooser time was 2.419 s using M1372's 0.934 s baseline and 12.3 SearchAgent decisions/game.

The screen failed its independent activation gate (6 changed roots vs the required 7), so it stopped before drawing hidden worlds or running terminal continuations. An integrity review found the preregistered cost projection double-counted baseline chooser time: the 2.419 s figure added M1372's existing 0.934 s to a full 12.3 × 120.8 ms candidate cost. Those 12.3 calls replace the baseline decisions. The corrected rough projection is 12.3 × 120.8 ms ≈1.49 s, below 1.9 s, though it is not a matched full-game timing measurement. The <=78 ms mean threshold came from the same mistaken arithmetic and is not valid cost evidence. The preregistered criteria were not changed; this correction limits inference. The activation miss alone justifies stopping. W/D/L value is unmeasured; no strength conclusion or default change follows.

A separate trace-enabled instrumentation smoke was retained and excluded from the registered action result. It changed 6/32 roots at 607.5 ms mean; tracing forced the slower Python route. The registered screen used tracing off. No outcome fields or hidden tile data were used for root selection.

## Evidence

`M1378_depth1_marginal_terminal_preregistration.md`, `M1378_actions_locked.json`, `M1378_runner.stdout.log`, `M1378_runner.stderr.log`, `M1378_trace_enabled_smoke_actions.json`, and `mitsake/scripts/m1378_depth1_marginal_terminal.py`. Source turn-file SHA-256: `2ea1138cd7ea24b2bc7aa93eccdb8929d86172df4591a49e131a9b510c029319`. No official seeds or external games were used.
