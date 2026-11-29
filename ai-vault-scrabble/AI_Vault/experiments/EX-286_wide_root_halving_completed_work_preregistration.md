---
title: EX-286 completed-work screen for adaptive wider-root allocation
agent_load: default
---

# EX-286: complete the wide-root halving schedule at matched CPU

## Rationale and hypothesis

This fresh local integration screen follows EX-285, which passed its pre-evaluation expected-root-work gate but hit the 6-second depth-2 cap before completing the adaptive schedule on 17/20 states. The wide treatment executed 3,562/5,376 allocated root slots, including 3,192 full depth-2 trials and 370 fallbacks; uniform control executed all 5,376 slots, including 3,014 full trials and 2,362 fallbacks. Treatment used 0.585x control CPU and agreed on 10/20 states versus 9/20, with a cluster interval [0,+15] points. Those data are not reused.

Hypothesis: letting the wide-support paired-halving treatment finish the same expected root-slot budget will raise its process CPU to the control range while preserving any local agreement advantage from its extra full depth-2 work and fewer fallback trials. This experiment tests cap completion and policy-reference agreement; it cannot establish full-game strength.

## Arms

Both arms use Rust, serial execution, `equity_score_union`, spread utility, uniform rack sampling, exact-endgame threshold 6, and matched initial search seeds. Expected root work remains `sum(R12*16)` versus `sum(R24*8)`.

- Control: requested width 12; uniform allocation; 16 trials per root; 6,000ms depth-2 cap.
- Treatment: requested width 24; full ranked union; `wide_paired_sequential_halving`; 8 trials per root; 12,000ms depth-2 cap.

The higher treatment cap is frozen from EX-285's cap-interruption diagnosis. It is intended to complete the already-fixed 8-trial schedule, not to expand the trial budget. Before decisions, actual root-work ratio must be in `[0.95,1.05]`. After decisions, aggregate completed depth-2 plus fallback slots must also match within `[0.95,1.05]`; otherwise action agreement is descriptive only. Aggregate treatment/control Mitsake process CPU ratio must independently be in `[0.95,1.05]`. Report depth-2 full/fallback counts, cap hits, total wall/CPU, actual root support and per-root visits.

## Correctness and frozen source

Use the separately named wide allocator and exact integer stage schedule already implemented for EX-285. Verify all treatment decisions retain and report the complete native width-24 union, stage rounds are positive and deterministic, uncapped schedule slots equal `R24*8`, and completed/fallback counters reconcile. Keep the Tier-1 synthetic fixture and unit tests. Run seedless preflight before any local generation label. Freeze code, runtime, host, inputs, helper/data hashes, positions, root counts, commands and arm configurations before outcome decisions.

## Fresh local cohort and bounds

Use ten independent local Greedy-vs-Greedy labels **2860101-2860110**, one early state (bag count 20-45) and one late state (bag count 2-14 with bag plus opponent rack >8) per game. Require all 20 states, ten game clusters and at least eight per stratum. No replacement, stratum change, or reuse. Retire the full block after any invocation.

Pinned Macondo v0.13.9 `SIMMING_BOT` is a single-threaded local policy reference, invoked once per state with deterministic seed. No cloud transfer, official match seed, full competitive match, promotion, or default change. Capture cap 240s; parent cap 1,200s; Macondo timeout 15s plus 20s outer watchdog. Stop/quarantine on first integrity failure.

## Analysis and advancement rule

Primary endpoint is paired action agreement with Macondo, reported overall and by stratum. The unit for uncertainty is source-game seed; use a 10,000-resample paired cluster bootstrap with frozen RNG seed 28699999.

Advance only if expected and completed root-work gates both pass, CPU ratio passes, treatment improves agreement by at least 3/20 states (15 points), and the cluster-bootstrap 95% interval lower endpoint is above zero. Otherwise close as unsupported or inconclusive. Agreement is a policy-reference metric, not a playing-strength oracle. No tuning/retesting on these positions.

## Reproduction

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/ex286_wide_root_halving_completed_work.py --preflight
& '.venv/Scripts/python.exe' scripts/ex286_wide_root_halving_completed_work.py --fixture-check
& '.venv/Scripts/python.exe' scripts/ex286_wide_root_halving_completed_work.py --execute
```

