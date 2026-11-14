# M550 preregistration: paired 3s versus 6s inference deadline

**Date:** 2026-11-13. **Class:** within-state mechanism isolation on opened M548 states; not confirmation or strength evidence.

## Hypothesis

M549 found an exploratory association between completed inference mini-sims and true-leave LiftBits. On the same nine M548 states, extending the parent decision context from 3s to 6s while holding the context-bound helper, leaf budget10, seed and thread fixed will increase completed sims and improve true-leave LiftBits.

## Frozen procedure

- Use all nine eligible M548 fixture states, same order and same known true leaves; no state removal/replacement. Existing 3s observations are the paired control.
- Run exactly one new call per state with 6s parent context, budget10, context-bound helper, same fixed action seed, lexicon, data, one thread, CGP/GCG, and 20s process timeout. Exact history parity preflight before each call. No retries. 180s total cap.
- Primary paired mechanism gate: LiftBits increase in at least 7/9 states. Report paired LiftBits and mini-sim changes, wall/context completion.

## Limits

This tests compute sufficiency on already opened positions; it cannot confirm generalization or establish decision quality/playing strength. No other budget, threshold, or production setting changes.
