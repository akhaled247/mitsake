# M1107 timing accounting correction

Date: 2026-12-19

## Finding

The M1107 `wall_ms` field is not an endgame-solver wall-time measurement. In `mitsake/scripts/m1107_bagempty_proof_audit.py`, the timer starts at line 34 and is stopped at line 48. In the `root_wdl` arm, the interval includes `copy.deepcopy(game)` and `child.apply(move)` after the native solver has returned (lines 36–38). In the recorded-action child arm, it includes `copy.deepcopy(game)` and `target.apply(chosen)` before calling the native solver (lines 40–45). These intervals include Python state-copy and transition costs unrelated to solver runtime.

The preserved result records demonstrate the impact:

| Opponent / seed | Arm | Recorded wall ms | Native ms | Complete |
|---|---|---:|---:|---|
| Quackle / 20301805 | root WDL | 10,731.83 | 36.39 | yes |
| Quackle / 20301805 | recorded-action child | 13,434.74 | 1,732.34 | yes |
| Quackle / 20301823 | root WDL | 17,284.99 | 0.86 | yes |
| Quackle / 20301823 | recorded-action child | 12,743.70 | 309.22 | yes |
| SIMMING / 20301836 | root WDL | 19,558.17 | 5,000.10 | no |
| SIMMING / 20301836 | recorded-action child | 14,765.20 | 97.04 | yes |
| SIMMING / 20301840 | root WDL | 15,994.57 | 0.43 | yes |
| SIMMING / 20301840 | recorded-action child | 12,531.80 | 0.00 | yes |

Thus the closeout's 10.7–19.6 second host-call figures cannot support a solver clock-overrun conclusion or a solver-vs-historical-decision-time comparison. The native elapsed field remains the relevant solver timing emitted by the binding, but this audit did not measure the complete production decision path with a clean outer timer. Timings do not establish achievable production latency.

## Disposition

M1107's frozen outcome evidence is unchanged: four public views, three complete root WDL calls, two complete root spread calls, two completed independent agreements, and zero strict verified missed wins. No seeds or games were added, and no source or champion default changed. The prior closeout statement that the host/native timing discrepancy itself blocks clock-safe integration is withdrawn. Any further performance claim requires a separately frozen measurement that brackets only the intended production path, while measuring complete decision wall time and retaining native phase telemetry.

Artifacts: `M1107_bagempty_champion_proof_closeout.md`, `M1107_bagempty_proof_results.json`, and `M1107_bagempty_proof_audit.py`.
