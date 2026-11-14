# Session 232 ? M-398 paired displacement gate failed

M-398 was preregistered before evaluation and run on the audited M-396 trace using a distinct M398 RNG namespace. Freeze checks and six focused tests passed. The exact 3,264-call schedule completed on 34/40 roots; six were killed/reaped at the 120-second cap, with zero integrity/implementation errors.

Gated minus unconditional protected regret was ?1.405 (root-bootstrap 95% CI [?3.662,+0.657]), failing the registered mean??2 and upper-CI<0 gate. The six-world gate selected no challengers. Mean holdout regret: narrow12 4.231, static protected 8.252, gated 6.847; gated remains 2.616 worse than narrow12. This is reused-position diagnostic evidence, not playing strength. Do not tune on these roots.

Artifacts: `M-398_paired_displacement_gate_results.md/.json`, progress journal, 34 per-root summaries/events, input freeze, preregistration, source notes, six-test file, and analysis hash manifest. Hashes are in `M-398_analysis_manifest.json`.

Next: preregister fresh M-399 seeds 20266980-20267019, freeze the same-budget two-finalist/12-shared-world schedule, collect public M-357 observations under the validated watchdog, run M-310, then analyze with at least 30 roots. No defaults, champion or promotion changes.
