# M627 clock feasibility disposition

**Date:** 2026-11-14  
**Status:** Feasibility failed; strength panel not started.  
**Primary family as registered:** Data/opponent characterization. This feasibility-only work does not advance the substantive-family streak under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`.

## Frozen gate

M627 requires a 2,000 ms total-decision envelope for Mitsake and Quackle Toronto. The adapter's preregistered wall tolerance is 2,100 ms. Exact loaded NWL23 membership passed (212,868/212,868 source words accepted; three invalid controls rejected). Scored smoke games terminate and every Mitsake move is checked independently for Quackle legality. The clock gate is the sole remaining stop condition.

## Clock results

| Diagnostic run | Seed / Mitsake seat | Result | Maximum Quackle decision | Maximum Mitsake decision | Gate |
|---|---:|---:|---:|---:|---|
| Baseline scored smoke | 78321 / 0 | terminal; spread +22 | 1,699 ms | 2,016 ms | Pass for this smoke only |
| Baseline reversed seat | 78321 / 1 | terminal; spread -14 | 4,319 ms | 2,019 ms | Fail |
| Endgame-dispatch-only patch | 78321 / 1 | terminal; spread -88 | 10,544 ms | 2,019 ms | Fail; pre-endgame recursion still unbounded |
| Endgame + pre-endgame dispatch patch | 78321 / 1 | terminal; spread +58 | 2,087 ms | 2,019 ms | Pass for this smoke only |
| Fresh smoke | 78322 / 0 | terminal; spread +86 | 2,125 ms | 2,018 ms | Fail |
| Fresh smoke | 78322 / 1 | terminal; spread -79 | 2,102 ms | 2,017 ms | Fail |
| Fresh smoke | 78323 / 0 | terminal; spread -102 | 2,365 ms | 1,877 ms | Fail |
| Fresh smoke | 78323 / 1 | terminal; spread +106 | 3,717 ms | 2,018 ms | Fail |

The four fresh patched-profile games all exceeded the 2,100 ms tolerance. The repeated 78321 runs were source-diagnosis experiments; all spreads above are excluded from strength analysis. Full per-ply JSON is in `bench-external/M-627_clock_smoke_results.json`.

## Cause and interpretation

Quackle's Toronto dispatch reaches its endgame delegate, but upstream recursive solvers dropped it. The external diagnostic patch propagated dispatch through `Endgame::reallyPlayOut` and through the nested `Resolvent` in `Preendgame::moves`, with an abort check after each hypothetical rack reply. It also returns a legal static move if an aborted exact solve has no completed candidate. These changes reduced one overrun path but did not pass the frozen total-clock gate.

The remaining source path is not strictly preemptible: `SmartBogowin::moves` performs `GamePosition::kibitz` before its first abort check, while `Simulator::simulate` checks only between simulation chunks. Treating the `ComputerDispatch` deadline as a hard 2-second execution bound would therefore be false. Adopting a longer budget after these diagnostics would change the preregistered compute condition, so it is not done here.

The exact external patch and source/binary hashes are recorded in `M-627_quackle_source_audit.md`. No Quackle implementation or dictionary data was copied into the Mitsake product.

## Disposition

Stop before the 40-game strength panel. All 20 reserved seeds `20270673-20270692` remain unused and are retired for M627; there are no match outcomes, strength estimates, or promotion evidence. Keep the M595 tested package, active champion, defaults, official Macondo court, and thresholds unchanged.

The next substantive hypothesis must be selected from a fresh slate comparing at least three distinct primary families. The diversity streak remains Evaluation/utility = 1 because M627 ended at protocol feasibility and did not test a playing mechanism. Keep M621 held-out outcomes sealed.

## Reproduction

The frozen M627 registration and clock amendment are in `M-627_quackle_cross_engine_preregistration.md` and `M-627_clock_budget_amendment.md`. External build/source directories and the exact patch hashes are documented in `M-627_quackle_source_audit.md`. Diagnostic adapter commands used seeds 78321-78323 and seats 0/1; none of the reserved panel seeds were used.
