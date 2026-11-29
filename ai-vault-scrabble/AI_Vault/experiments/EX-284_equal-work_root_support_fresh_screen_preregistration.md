---
title: EX-284 fresh equal-work root-support screen
agent_load: default
---

# EX-284: fresh root-support screen at matched expected root work

## Authority and lineage

This is a bounded integration screen under the active established-method integration mission. It follows EX-283's pre-evaluation feasibility stop. EX-283 evaluated no Mitsake or Macondo decisions; its positions and local seed labels are retired and will not be reused. EX-283 observed aggregate root counts of 392 at requested width 12 and 766 at width 24, a ratio of 1.9541. The new 16-versus-8 schedule has predicted work ratio `766*8/(392*16) = 0.97704` on that feasibility cohort. This is a schedule estimate only. EX-284 uses fresh independent positions and will not use the earlier positions for outcomes or tuning.

Primary mechanism: root candidate support and fixed-budget allocation. Macondo v0.13.9's broad root support motivates comparing requested Mitsake widths 12 and 24 while reducing trials per root. No production default or champion change is authorized.

## Hypothesis and falsification

At matched expected root work and measured single-process CPU, width 24 with 8 trials per candidate will increase agreement with the pinned Macondo v0.13.9 `SIMMING_BOT` choice compared with width 12 and 16 trials. The proposed cause is improved action support: the wider static candidate union may retain a move selected by a stronger search that the narrower set excludes, while fewer trials per candidate hold work roughly fixed.

The screen fails to support the hypothesis if the treatment does not improve agreement by the frozen advancement amount, or if root-work or process-CPU matching fails. Macondo action agreement is a local policy-reference metric, not an exact correctness oracle or playing-strength claim.

## Frozen arms

Both arms use the Rust engine, single-threaded depth-2 rollouts, `equity_score_union`, spread utility, uniform rack sampling, a 6,000ms per-decision cap, exact-endgame threshold 6, and no optional search flags. Both use the same initial Mitsake seed per paired state. Arm order is counterbalanced by state index.

| Arm | Requested candidates | Trials per candidate |
|---|---:|---:|
| Control | 12 | 16 |
| Treatment | 24 | 8 |

Before any Mitsake search or Macondo decision, compute actual root counts on every fresh captured state using the frozen native ranking function. Aggregate expected work is `sum(R12*16)` and `sum(R24*8)`. Evaluation is eligible only when treatment/control is within `[0.95, 1.05]`. No schedule adjustment is allowed on these positions. Measured aggregate process CPU ratio is a separate hard gate in `[0.95, 1.05]`. Report paired wall time, actual roots, completed trials, depth, caps/fallbacks, and worker count.

## Position generation and resource bounds

Use local state-generation labels **2840101-2840112**, one independent Greedy-vs-Greedy game per label. Capture at most one early state (bag count 20-45) and one late state (bag count 2-14 with bag plus opponent rack greater than 8) per game. Require at least 20 states across 10 game clusters and at least 8 states in each stratum; target 24. No replacement labels or changed strata. Retire the whole range after any invocation.

Positions and NWL23 processing stay on this host. No cloud transfer, official match seeds, full games against Macondo, or promotion evidence. Capture cap 240 seconds; parent cap 1,200 seconds; Macondo decision timeout 15 seconds and outer timeout 20 seconds. Macondo uses one SIMMING thread, deterministic per-state seed, and one invocation per state. Its helper/data and Mitsake inputs, runtime, host summary, commands, and configurations are frozen after capture and before outcomes.

## Integrity and analysis

The seedless preflight must validate assets, reservation, exact arm settings, root-count code, and output paths without invoking game seeds, search, or Macondo. Persist captured states, source/input hashes, runtime/hardware metadata, exact invocation recipe, per-state hashes, helper stdout/stderr digests, action legality checks, process wall/CPU, and search telemetry. Stop at the first protocol, source, telemetry, legality, or helper error; quarantine incomplete outcomes and retire the seed range.

Primary metric is paired action agreement. Summarize raw counts and rates overall and by stratum; the uncertainty unit is the source-game seed. Use a paired game-cluster bootstrap with 10,000 resamples and RNG seed 28499999. Advance only to a separately preregistered competitive development screen if all integrity and compute gates pass, treatment gains at least 3 of 24 agreements (12.5 percentage points) or the same three-state and 12.5-point criteria at a shorter eligible denominator, and the 95% cluster interval's lower endpoint is above zero. Retain the minimum cluster and stratum gates. Otherwise close as unsupported or inconclusive; do not tune or repeat on these states.

## Reproduction

From `mitsake/`, run the exact commands:

```powershell
& '.venv/Scripts/python.exe' scripts/ex284_equal_work_root_support.py --preflight
& '.venv/Scripts/python.exe' scripts/ex284_equal_work_root_support.py --execute
```

