# M679 disposition: shared super-rack likelihood

**Date:** 2026-11-16. **Class:** runtime/correctness infrastructure algorithm; no family streak change. **Result:** Tier 1 exact move/probability parity passed; Tier 2 paired latency gates passed on fresh local low-bag transitions.

## Tier 1 correctness

The opt-in Rust function generates moves once from the coordinatewise super-rack, filters placements over seven tiles, then applies per-rack natural/blank compatibility masks and updates each rack's equity softmax. Two NWL23 fixtures passed. The opening fixture includes a blank-as-letter action and duplicate natural letters. The board-hook fixture includes an actual crossword; its coordinatewise super-rack has more than seven tiles and contains combinations absent from any individual rack. For each candidate rack, exact legal move identity sets from the independently generated super-rack filtered by direct per-rack token subtraction matched the native independent list. Legal counts matched exactly and T6 action probabilities differed by at most 1e-12. Invalid non-seven-tile support is rejected.

Command from `mitsake/`: `\.venv\Scripts\python.exe -m maturin develop --release`, then `\.venv\Scripts\python.exe -m pytest tests/test_m679_shared_superrack.py -q` (2 passed).

## Tier 2 local paired runtime

The one-shot cohort ran 20 fresh local NWL23 RandomAgent games (seeds 6790001–6790020), yielding **27** low-bag public transitions across 19 games. All games terminated; no hidden rack label, rack contents, or action scores were persisted. Count mismatches: **0**. Maximum action-probability difference: **4.17e-17**.

| Measure | Independent per-rack | Shared super-rack |
|---|---:|---:|
| Median likelihood time | 70.27ms | 22.99ms |
| p95 likelihood time | 1,111.46ms | 113.24ms |
| Maximum likelihood time | 1,531.54ms | 183.25ms |

The paired median shared/reference ratio was **0.3473**, and the shared path was faster on **27/27** states. All shared calls finished within both 1,200ms and 2,000ms. Support size median/max was 56/210 racks; super-rack size median/max 11/14 tiles; generated move count median/max 467/6,212. The registered parity, relative-speed, win-fraction, and absolute-runtime gates pass.

## Limits and disposition

This establishes a useful exact-likelihood runtime improvement on the sampled low-bag local domain. It does not validate Macondo rack prediction, engine strength, opponent generality, or the move generator above the registered support sizes. The candidate remains opt-in and is not wired into production or champion behavior.

Retire local seeds **6790001–6790020**. No Macondo seeds or rack labels were used; next fresh Macondo seed remains **20296238**. No competitive-strength claim or production/default/champion/EX-182/ladder change.

The next slate may re-register the previously infeasible M676 predictive question using this new exact runtime, against fresh Macondo games and the unchanged T6/gamma=1 particle control, or pursue the independent late-bag search and utility alternatives. M676 data/results remain closed.
