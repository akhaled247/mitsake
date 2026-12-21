# M-1043 closeout ? amortized movegen deadline polling

**Decision: REVERT the M-1043 64-node polling cadence; retain the M-1042 absolute deadline origin package.** The frozen work-cost keep gate requires at least 98% of C1185 full trials in every phase.

The local profile completed on fresh fixtures 10405007/17/27 with four randomized paired repeats per phase. C1185 versus T1200 full trials were early 689 vs 686 (99.56%), mid 596 vs 549 (92.11%), and late 1365 vs 1328 (97.29%). Mid and late fail the preregistered gate. All treatment actions were legal; bounded treatment interrupted on all four repeats per phase; maximum T1200 root wall was 1237.877 ms (1320 ms bound). No-deadline parity passed all three fixtures: support/root IDs and selected action matched, full trials equaled support ?64, with no cap or interruption. Integrity gates pass; work-cost gate fails, so cadence change is reverted without changing criteria.

Artifacts: `M-1043_profile.json`, `M-1043_progress.jsonl`, `M-1043_disjoint_smoke.json`, `M-1043_smoke_progress.jsonl`, preregistration and runner in this directory / `mitsake/scripts`. All seeds were local, fresh, and retired. M1038 remains reserved and uninvoked.

M1042 remains the validated opt-in cooperative deadline package; this local work profile makes no competitive-strength claim.
