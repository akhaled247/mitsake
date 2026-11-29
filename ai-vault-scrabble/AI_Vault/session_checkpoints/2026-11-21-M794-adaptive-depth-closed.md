# M794 closure checkpoint — adaptive depth four did not advance

## Verified state

The M793 parallel four-ply worker passed fixed-world serial parity on six legal NWL23 late states and a blank-first residual draw. Tile conservation exposed and localized a fourth-own-move board transition defect, which was fixed. Forced interruption at each worker ply returned no partial result; serial PRNG rollback and real parallel zero-cap legal fallback passed. M793's 12-position pilot completed the four-ply treatment in all six eligible states, with no cap/fallback or >250ms overrun. No competitive claim follows from those checks.

M794 was preregistered, frozen over 23 source/config inputs, reserved on fresh seeds 20297461-20297468, and passed exact-command zero-game preflight before invoking games. Collection then completed all 8/8 paired clusters and 32 games with full integrity. The frozen aggregator was run exactly once. Adaptive-minus-control mean spread was +6.0, cluster t95 [-26.32,+38.32], below the +8/lower>0 criterion. Adaptive absolute spread was +16.75, t95 [-8.23,+41.73], W/D/L 8-0-8; absolute gate failed. No arm selected; no confirmation, production default, champion, or promotion change. Both arms passed decision-wall-vs-Macondo, at ratios 0.04198 control / 0.05099 adaptive, but Mitsake CPU ratios were only 0.01687 / 0.02294. This is not compute-matched strength. Adaptive depth four activated on 13/180 decisions (7.2%), with zero cap hits/fallbacks. M794 data and aggregate are final; do not rerun the aggregate or tune on these seeds.

Seeds 20297461-20297468 are consumed. Next fresh official seed: 20297469.

## Current decision

Do not advance M794's exact four-ply package. The next candidate selected for preregistration is a six-ply parallel continuation when unseen tiles are 9-14. This extends the source-backed Macondo v0.13.9 phase horizon beyond M794's four-ply approximation. It is a hypothesis, not an assumed gain. No M795 seed block is reserved.

## Exact next steps

1. Inspect and document the Rust serial `depth2_trial_value` and parallel worker transitions for six plies, especially bag depletion, blank refills, terminal states, final own-move board application, and cancellation between plies.
2. Preregister M795 before implementation or target-seed use. Freeze control/treatment, source provenance, target effect/gates, sample/resource limits and fresh seed range; require no-default change.
3. Extend the pure-Rust worker to six plies behind the existing opt-in path. Add identical-world value parity, conservation, blank/empty-bag/terminal fixtures, forced interruption at every ply, PRNG rollback and legal fallback checks. Run targeted Python/Rust correctness checks and release build.
4. Run seedless NWL23 feasibility on representative positions with the frozen 16-worker, 12-candidate, 16-trial, 6,000ms court. Record actual depth dispatch, completed trials, CPU, wall, cap hits and fallback. Do not reserve fresh seeds if parity, legal fallback or operational gates fail.
5. If Tier 1/2 pass, make a fresh preregistered development screen on unexposed seeds beginning at 20297469. Preserve seat swaps, identical initial racks/bag, pinned Macondo v0.13.9 SIMMING_BOT at 16 threads, integrity-only progress, source freeze and one-shot analysis. M794 seeds cannot be reused.

## Artifacts

`experiments/M-793_disposition.md`, `M-793_parallel_late_pilot.json`, `M-793_fixed_world_parity.json`, `M-793_blank_world_probe.json`; M794 preregistration, source freeze, seed reservation, preflight, collection progress, full data, one-shot aggregate and disposition; current routes in `AI_Vault/AGENT_CURRENT.md`, `tasks/todo.md` and `tasks/plan.md`.

No commit or push was made. Preserve the shared dirty worktree.


M795 preregistration is now complete: `experiments/M-795_six_ply_late_depth_preregistration.md`. The active next action is implementation/correctness and seedless feasibility; proposed fresh cluster seeds 20297469-20297476 remain unreserved.
