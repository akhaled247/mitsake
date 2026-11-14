# M548 preregistration: independent posterior replication on ten fresh games

**Date:** 2026-11-13. **Class:** independent posterior mechanism replication; not a strength test.

## Hypothesis

M545's positive true-leave LiftBits will replicate in at least 70% of qualifying states from an independent ten-game cohort under the same context-bound inference procedure. Clock overruns remain a separate feasibility concern.

## Frozen selection and method

- Input cohort is M547 seeds 20269718-20269727 (Macondo 6s data collection). Use exactly the first qualifying state per game, chronological rule identical to M545: at least five prior search plays; bag >=25; immediately preceding row is a search-seat play using 1-6 tiles; current row is Macondo-to-move play. No score/outcome or inference-based reselection. No replacements.
- Reuse the M545 board-delta-derived GCG geometry, dots on all preexisting squares, public CGP and prior-move true-leave definition. One state maximum per seed.
- Use isolated context-bound Macondo v0.13.9 helper, NWL23, same fixed seed/thread, budget10 and 3s decision context; one call/state, exact parity preflight, 20s per call, 120s combined cap. Do not modify treatment after M545.

## Gates

Require >=8 eligible states, exact parity and inference attempt on every selected state, and no helper process timeout. Mechanism replication gate: positive LiftBits in >=70% of eligible states. Report all lifts and clock/context status. These are posterior information results only; no decision-quality/playing-strength inference or promotion. No defaults/champion change.
