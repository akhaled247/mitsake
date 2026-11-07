# Session 174 - EX-277 paired screen disposition (2026-11-06)

## Outcome

EX-277 tested a Rust root move-instability clock under the owner-approved post-EX-239 exploration policy. Rung 13 remains blocked; EX-182 remains the frozen promotion court.

Treatment/control used paired seeds `20266109-20266113` and completed all five games in each arm. Treatment mean was +9.0 (95% CI [-64.41, +82.41], W-D-L 3-0-2, score rate .60); flat control mean was +59.8 ([-24.01, +143.61], W-D-L 3-1-1, score rate .70). Paired treatment-minus-control spread mean was -50.8 (95% paired t CI [-193.33, +91.73]). Neither result is a promotion test.

Treatment averaged 4,374.144ms/search decision; control averaged 6,015.112ms, a -27.28% difference that fails the preregistered +/-5% match gate. Treatment was not crushed, but no exploration confirm or hasty guardrail was eligible. Retire conditional blocks `20266114-20266133` and `20266134-20266138`; next fresh strength seed is `20266139`.

Both five-game panels were replayed with matching flags. Treatment exact move agreement was 33/59; control was 17/58. Replay outcomes diverged materially, so live panel JSON remains authoritative. Results and loss patterns are in [EX-277 results](../experiments/EX-277_move_instability_clock_results.md); treatment replay is `experiments/traces/EX-277_move_stability_replay.jsonl`, control replay is `experiments/traces/EX-277_flat_control_replay.jsonl`.

## Validation and policy

Focused pre-change baseline passed 4 tests. Rust stopping-rule tests passed 2/2; focused Python configuration/replay tests passed 3/3; native move/diagnostics smoke passed 1/1; Rust release extension built successfully. Full pytest was not run because the owner-approved policy requires focused checks and a release build after EX-239, while preserving all quality floors. No quality floor or test was weakened. No commit was made.

EX-277 used the 6,000ms exploration cap, paired arms, a 2-hour limit per five-game screen, actual compute matching, and mandatory full replays. The goal remains active under the exploration policy; M-309 is the next survey task.

Code/screens ran on dirty worktree HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the hash does not contain the uncommitted work. No default or champion change was made.
