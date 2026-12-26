# M1370 closeout — 10-rollout SIMMING still missed the hard stop

**Disposition: feasibility gate failed; no strength inference.** No official seed was used and no game outcome or final spread was computed.

On fresh development seed 13690003, pinned Macondo v1.0.8 SIMMING with a 10-rollout cap returned 24 legal moves on the self-play trajectory. The next search did not return a move before the stop grace expired; elapsed wall was 2,001.555 ms under the registered 2,050 ms ceiling. Natural game end was not reached. The fixed source hash matched the pre-run freeze.

Reducing the rollout cap from 100 to 10 did not make this policy reliably clock-feasible. The standard SIMMING rung remains untested under fair clocks. M1368's `go auto` SIU path already has a proven per-search `movetime` deadline in the existing EX043 harness and is the next accessible serious-opponent comparison; its rung identity will be reported literally as `go auto`, not as the `SIMMING_BOT` automatic-runner configuration.

Evidence: `M1370_simming_clock_probe.json`, `M1370_simming_clock_probe_source_freeze.json`, `M1370_simming_clock_probe_preregistration.md`, `M1369_simming_clock_probe/main.go`, and the M1369 closeout.
