---
title: EX-283 equal-work root-support integration screen
agent_load: default
---

# EX-283: broader root support at a fixed per-decision work budget

## Classification and authority

This is an integration screen for a mechanism already used by pinned Macondo v0.13.9: expose a broad statically ranked move set to SIMMING, then spend a bounded simulation budget across it. It is not an M874/discovery-family experiment, does not change a champion/default, and is not strength evidence. The current integration-efficiency mission authorizes isolated comparisons of established integrations.

Primary mechanism: root candidate support and fixed-budget allocation. The sole treatment package jointly increases requested `equity_score_union` width and reduces trials per root to hold expected total root-trial work constant. This package tests breadth-versus-sampling allocation as one integration mechanism; no result will be attributed to width alone.

## Hypothesis

At approximately matched Mitsake root-trial work and process CPU, expanding root support from requested width 12 to 24 while reducing trials per candidate will increase agreement with the pinned Macondo v0.13.9 `SIMMING_BOT` choice. Mechanism: a broader supported action set can include a move the narrower static filter excludes, while reducing per-root trials pays for the additional candidates.

This is falsified for the tested strata if the treatment does not improve action agreement, or if CPU cannot be matched within the frozen tolerance. Macondo's selected move is a policy reference, not an exact oracle. Agreement is not a playing-strength claim.

## Arms and compute matching

Both arms use Rust, single-threaded Mitsake depth-2 rollouts, `equity_score_union`, spread utility, uniform rack sampling, 6,000ms per-decision cap, exact-endgame threshold 6, no optional search flags, and the same seed per paired state.

| Arm | Requested candidates | Trials/candidate | Nominal requested product |
|---|---:|---:|---:|
| Control | 12 | 16 | 192 |
| Treatment | 24 | 9 | 216 |

The nominal products are not equal because `equity_score_union` returns more than the requested width. Before any search or Macondo action is evaluated, the runner will use the frozen native candidate-ranking function on the captured states to record the actual root count `R12` and `R24`. It will calculate total expected root trials for the fixed 16/9 schedules. The cohort is eligible only if the aggregate expected root-trial ratio is in `[0.95, 1.05]`; otherwise stop before decision evaluation as a work-match feasibility failure. No outcome data may be inspected or used to change the schedule.

Measured Mitsake process CPU is a separate hard integrity gate: aggregate treatment/control CPU ratio must be in `[0.95, 1.05]`. Also report paired wall ratio, per-state root counts, completed trials, caps/fallbacks, completed depth, and worker count. If either work-match gate fails, action-agreement results are descriptive only and the integration is not advanced.

## Positions and seed policy

Use the reserved local state-generation labels `2830101-2830112`, one independent Greedy-vs-Greedy game per label. Capture at most one state per game from each frozen stratum:

- Early simulation: bag count 20-45.
- Late simulation: bag count 2-14 and `bag_count + opponent_rack_size > 8`.

Both strata remain on Macondo's ordinary SIMMING route rather than its endgame/pre-endgame dispatch. Search captures the first state encountered in each stratum before applying that turn's move. Require at least 20 states across at least 10 game clusters, with at least eight states in each stratum. Stop after all 12 seeds or the 240-second capture cap; no replacement seeds or changed strata. Retire the entire range after any invocation.

All positions, local NWL23 processing, and Macondo calls remain on this host. No cloud transfer or official game seed is used. M796's host event bars long full-match work; this screen has a 20-minute parent cap and is not a full-match substitute.

## Opponent, commands, and source freeze

Reference: pinned Macondo v0.13.9 `SIMMING_BOT`, exact local helper and NWL23 data paths already used by M821. Freeze helper hash, data hashes, and `MACONDO_BOT_SIM_THREADS=1`; verify from helper source that SIMMING retains `Stop99`. Mitsake uses one worker in both arms. Freeze source, lexicon, position file, configuration, seed manifest, interpreter/runtime version, hardware/OS summary, and exact commands after position capture and before arm evaluation.

Use common initial `SearchAgent` seed per paired state; run arms in counterbalanced order by state index. Give Macondo a deterministic per-state master seed and invoke it once per state. The runner must persist stdout/stderr digests, command/environment, state hash, action, legality/invariant checks, process wall/CPU, and per-arm search telemetry before continuing.

The exact source-to-Mitsake mechanism reference is pinned Macondo v0.13.9 `ai/bot/elite.go`: `eliteBestPlay` supplies `GenerateMoves(100)` to `nonEndgameBest`, which calls `Simmer.PrepareSim` and `Stop99`. Source is GPL-3.0 and is a behavioral reference only; do not copy code. Mitsake's `search::rank_search_candidates` is the treatment support implementation.

## Outcomes and frozen advancement rule

Primary endpoint: paired action agreement with Macondo, summarized by stratum and overall. The unit for uncertainty is the source game seed; use a paired cluster bootstrap with 10,000 resamples and a frozen seed for the analysis RNG. Report the raw count, percentage, paired difference, and 95% cluster interval.

Advance this component only to a separately preregistered competitive development screen if all integrity and compute gates pass, treatment agreement improves by at least 3 of 24 states (12.5 percentage points), and the 95% cluster interval for the paired difference has lower endpoint above zero. If fewer than 24 states are captured, apply the same three-state and 12.5-point thresholds to the captured denominator but retain the minimum cluster/stratum gates. Otherwise close as no supported local reference gain or inconclusive, as appropriate. No repeated peeking, tuning, or use of these states in a later test.

## Correctness, resource, and stop rules

- Seedless exact-command preflight must validate the helper/data, seed reservation, arm configs, actual root-count calculation, and output paths without a game/search/Macondo decision.
- Every captured state must preserve tile invariants and have nonempty legal root support; both selected moves and Macondo reference moves must replay legally.
- Stop on first seed-binding, protocol, legality, source-hash, telemetry, or helper-integrity failure. Quarantine partial arm outcomes; retire the full local range. Do not aggregate an incomplete cohort.
- Parent wall cap: 1,200 seconds. Per-Macondo-call timeout: 15 seconds; outer helper watchdog: 20 seconds. Record process CPU and actual worker count. No retries or replacements.
- This local diagnostic cannot promote Mitsake, establish a strength or efficiency advantage per game, change defaults, or satisfy the owner’s competitive-evaluation milestone.

## Reproduction

From repository root, after source freeze and successful preflight:

```powershell
Set-Location mitsake
& '.venv/Scripts/python.exe' scripts/ex283_equal_work_root_support.py --preflight
& '.venv/Scripts/python.exe' scripts/ex283_equal_work_root_support.py --execute
```

