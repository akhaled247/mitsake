# M1369 closeout — 100-rollout SIMMING did not return under the clock

**Disposition: feasibility gate failed; no strength inference.** The official M1368 SIMMING rung remains untested. No official seeds were used and no W/D/L or final-score result was computed.

Macondo v1.0.8's `siuengine.Engine.Search` can send `stop` at a host deadline, but `automatic.GameRunner` gives `go turn` a one-hour limit and does not propagate a millisecond budget. A direct pinned SIU harness with `StopGrace=50ms` and a 1,900ms search limit was registered to test a 100-rollout budget on fresh self-play. On development seed 13690002, 19 legal moves returned; the 20th search timed out at 2,000.918ms without a move. Cap 100 is not clock-feasible under the frozen 2,050ms rule on this trajectory.

A prior single-opening activation screen (seed 13968001; outside the registered confirmation cohort) returned in 70.931ms, 146.441ms, and 933.899ms at caps 1, 10, and 100. These are exploratory timing observations only and do not establish a generally safe cap.

The next diagnostic lowers the rollout cap to 10 on a fresh development seed. A pass would support only a new fair-clock comparison against that explicitly budgeted configuration, not clearing the standard SIMMING rung. Evidence: `M1369_simming_clock_probe.json`, the preregistration and amendment 01, `source_freeze.json`, and `main.go`.
