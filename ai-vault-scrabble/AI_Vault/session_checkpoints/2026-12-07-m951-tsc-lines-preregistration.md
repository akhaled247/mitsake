---
title: M951 coarse scan-line TSC attribution preregistration
audience: agent
agent_load: default
date: 2026-12-07
---

# M951 coarse scan-line TSC attribution preregistration

## Question

Can one ordered TSC interval per traversed scan line, paired with per-line
occupied/empty/terminal operation counts, estimate traversal category costs
with materially lower perturbation than the failed per-operation TSC timer?

This is measurement-only. It does not authorize an engine optimization, game,
benchmark, Macondo comparison, seed reservation, or default change.

## Frozen workload and controls

- Reuse the same 20 eligible M951 mid-bag public positions from traces
  `20298091`–`20298110`.
- Isolated release wheel with `maxscore-profile`; never install into the venv.
- Pin only the diagnostic Python process to one allowed logical CPU, record and
  restore its original affinity.
- Position-major; one ordinary movegen warmup, then 80 paired repetitions per
  position. Pair TSC line mode (`split_clock="tsc_lines"`) with counts-only
  (`split_timers=false`) in AB/BA blocks of 16.
- Require move/count/warmup parity, stable operation counts per position, all
  eligible line records to have nonnegative counts, and no TSC_AUX migration
  reject for the primary analysis. Keep rejected rows in raw output and exclude
  the entire affected call from parent/line timing ratios.
- No outcome or game fields are opened. Diagnostic RNG is fixed at 0.

## Primary integrity and perturbation gates

1. All 1,600 matched pairs complete with parity and stable operation counts.
2. Every kept call has positive parent ticks, zero rejects, and a line-tick sum
   no greater than parent ticks. Report any rejected call separately.
3. Timed/counts-only `walk_elapsed_ns` ratio has its paired 95% CI entirely
   within **[0.95, 1.05]**. Otherwise the line profiler is too intrusive for
   production attribution.

## Preregistered regression

Aggregate repeated timings to one mean per position × `(orientation, fixed
lane)` so repeated calls are not treated as independent positions. Fit ordinary
least squares:

`line_ticks ~ intercept + orientation + occupied_ops + empty_ops + terminal_ops`

Also fit an orientation-only baseline. Use 5,000 position-cluster bootstrap
replicates (seed **20261209**) for coefficient and prediction uncertainty.
Report standardized design condition number, per-predictor VIF, residual
diagnostics, and leave-one-position-out predictions.

The regression qualifies only if all are met:

- Maximum VIF **< 10** and standardized condition number **< 30**.
- Each category slope is positive and its 95% position-cluster interval is
  strictly above zero.
- Leave-one-position-out `R² >= 0.70` and RMSE is at least **20% lower** than
  the orientation-only baseline.

If any protocol, perturbation, or regression gate fails, retain raw results,
label attribution **NO-GO**, and do not tune the model or choose an optimization
from these data. Report the failure and next independent measurement design.

