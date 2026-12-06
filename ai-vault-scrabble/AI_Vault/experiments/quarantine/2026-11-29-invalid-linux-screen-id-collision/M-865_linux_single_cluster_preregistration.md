# M865 Linux single-cluster feasibility screen preregistration

Registered before the first game. This is a runner and integrity feasibility screen, not a strength result or promotion experiment.

## Question

Can the frozen M794 control and M796 six-ply treatment both complete a seat-swapped NWL23 cluster against pinned Macondo v0.13.9 SIMMING_BOT on the Linux cloud host, with helper coverage and resource accounting intact?

## Design

- Fresh cluster seed: 20297485, reserved only for M865.
- Four games total. Each arm plays two seat-swapped games on the same seed, preserving each engine's initial rack across the seat reversal.
- Control: M794 baseline package, 12 candidates, 16 trials, depth-two rollout, 6,000 ms rollout cap, equity_score_union candidate pool, parallel rollouts, legacy-fixed root policy, spread objective, exact endgame threshold six.
- Treatment: identical settings, with adaptive late-game depth enabled at six plies for unseen counts 9-14.
- Opponent: Macondo v0.13.9 SIMMING_BOT, NWL23, 16 simulation threads.
- Mitsake runtime: Rust engine, 16 parallel workers. All other process-level settings and hardware are shared.
- Arm order is control then treatment. No restarts, substitutions, or seed reuse.

## Outcomes and stop rules

Record completion status, scores/spread, game end reason, wall and CPU time, helper calls and failures, depth dispatch counts, cap hits, and source/runtime hashes. Stop the entire screen on the first incomplete game, timeout, illegal action, missing helper coverage, or configuration/hash mismatch. Preserve partial outputs and do not inspect comparative game outcomes after an integrity stop.

A completed one-cluster result has no useful strength uncertainty estimate. Report raw paired outcomes descriptively only. It cannot establish strength, total-game efficiency, or promotion. Any larger comparison requires a new preregistration and fresh seed block.

## Seed ledger

Seed 20297485 was the next fresh official seed after the retired M796 reservation. It is reserved by this M865 protocol and must not be used by another experiment.
