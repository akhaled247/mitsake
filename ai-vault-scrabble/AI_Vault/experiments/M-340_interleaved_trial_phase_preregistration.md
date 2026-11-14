# M-340 preregistration: interleaved trial-phase attribution

## Question

M-338's phase breakdown was excluded because its cross-run overhead estimate was 18.6%; M-339 then showed effectively zero profiling overhead in same-process interleaved calls. In a paired design, how much of the non-reply trial body is setup versus post-reply transition/value work?

## Hypotheses

H340a: setup is >=60% of (trial body - reply generation) on at least16/20 positions. H340b: post-reply remainder is >=60% on at least16/20. If neither passes, classify mixed. These are the unchanged M-338 mechanism thresholds.

## Method

Repeat M-339's interleaved same-process design on the same 20 states, 12 candidates, `trials=8` per candidate, 60,000ms cap, one warmup and two measured pairs per state. Use one profiling-off agent and one profiling-on agent with identical seed; alternate order by state and pair and reset RNG before each call. Record trial body, reply, setup, and full-call elapsed for profiling-on; action/work/cap parity for both. Compare paired on/off full-call times. Calculate phase ratios from per-state medians of the two profiling-on samples.

## Gates

Validity requires all 20 positions, no cap hits, exact on/off action and work parity on every pair, finite nonnegative timers, setup+reply <= trial body +2ms, and median paired overhead <=10%. If invalid, stage shares are descriptive only.

Support H340a or H340b independently if its phase reaches >=60% on at least16/20 states. Otherwise the phase attribution is mixed. No changed threshold or production action follows from this run.

## Scope

This is a fixed-work local mechanism diagnostic only. It makes no strength claim and uses no competitive seed. The previous M-338 result remains recorded as an overhead-gate failure; M-340 is an independent interleaved repeat, not a retroactive edit to that result.

Registered 2026-11-07 before M-340 execution.
