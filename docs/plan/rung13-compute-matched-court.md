# Rung 13 compute-matched court proposal

**Status:** Draft design; not a preregistration. No seeds reserved and no panel authorized by this note.

## Purpose

Measure Mitsake against Macondo `SIMMING_BOT` under equal per-decision compute, while preserving the existing EX-182 promotion reference unchanged. The proposed court isolates the question of playing strength at a matched budget from the current comparison against Macondo's natural runtime.

## Evidence motivating a second court

The M649 turn traces contain 240 Mitsake decisions and 245 Macondo decisions across the paired control and treatment panels. Recorded wall-clock decision time was:

| Agent | Median | Mean | Maximum |
|---|---:|---:|---:|
| Mitsake | 0.92 s | 0.92 s | 2.37 s |
| Macondo `SIMMING_BOT` | 2.15 s | 3.16 s | 11.72 s |

These are wall-clock measurements, not CPU-time measurements. Macondo's per-call time may include process and harness overhead. The configured 24-second Macondo helper context is a watchdog, not evidence that the bot spends 24 seconds on each move. A source audit in progress has found that the helper derives a separate internal deadline from game-clock state, with a default hard limit of 180 seconds; the EX-182-derived court did not freeze that as a per-move budget. Record CPU time, effective internal deadline, and actual search work before treating elapsed-time ratios as compute ratios.

## Court design

### Historical promotion court

Keep EX-182 frozen: Rust depth 2, 1,200 ms rollout cap, 12 candidates, eight requested trials, `equity_score_union`, max-score inner reply, legacy rollout utility and transition, uniform rack model and allocation, spread objective, exact-endgame threshold 6, and existing score-sacrifice guard. EX-182 remains the only current promotion reference unless the project owner separately adopts a future court.

### Proposed equal-budget diagnostic court

- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`; lexicon NWL23.
- Run both engines on the same machine with one search worker each.
- Enforce a shared **3,000 ms per-decision wall-clock budget** through each engine's internal search deadline. This is a proposed starting budget based on the observed Macondo median/mean; verify the timing method before preregistration.
- Macondo must stop gracefully and return its best completed legal move. Do not use an external process kill as the budget mechanism. If the helper cannot honor an internal deadline safely, keep this court blocked until that support is available.
- Measure per-decision wall and CPU time, process/harness overhead, completed simulations or nodes, partial/fallback work, and deadline behavior for both engines.
- Use rack-preserving paired seed blocks and seat swaps. Set the number of independent seed clusters from a power calculation using historical cluster-level variance; if that sample is infeasible, label the result exploratory and underpowered.
- Report this result separately from EX-182. It is a compute-matched strength result, not an EX-182 clearance.

The 3-second cap is a design proposal, not yet validated against Macondo's internal stopping behavior. If profiling shows that a different cap better represents an equal resource budget, choose it before registering seeds and freeze it in the preregistration.

## Gates before collection

1. Complete a fixed-position timing profile for both bots, separating CPU time, wall time, and helper startup overhead.
2. Verify that the Macondo bot can be interrupted at its internal deadline without losing the best-so-far move, panicking, or changing endgame semantics.
3. Confirm single-worker parity and identical board, rack, lexicon, rules, and endgame treatment.
4. Follow the active research-diversity policy and produce the required candidate slate before selecting a new experiment.
5. Preregister the treatment, seeds, budget, sample-size method, integrity checks, and analysis before any strength panel.

## Boundaries

This draft does not edit EX-182, reserve or reuse seeds, change Mitsake defaults, alter the promotion threshold, or claim a strength gain. Exploration remains governed by the approved exploration policy; official rung promotion remains governed by the S4 promotion criterion.
