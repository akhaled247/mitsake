# 2026-11-20 M760?M764 research checkpoint

## Authoritative state

- Current route: `RUN_M765_PER_ROOT_WORKLOAD_DIAGNOSTIC` in `tasks/todo.md` and `AI_Vault/AGENT_CURRENT.md`.
- Mission: established-method integration/efficiency objective versus pinned Macondo v0.13.9 SIMMING. Keep the champion and production defaults unchanged.
- Official seeds: M760 retired 20297200?20297207; next fresh Macondo seed 20297208. M761?M764 used local deterministic position seeds only.

## Evidence

- M760: 16/16 arm-seed cells and 32 games passed integrity. Mean paired-minus-uniform spread +18.3; descriptive 95% cluster interval [-75.4,+112.0], 4 positive/4 negative clusters. Paired CPU +8.6%; decision wall +5.3%. No general strength or efficiency improvement.
- M761: 39/40 matched opening pairs valid; paired/uniform geometric wall 0.934, CPU 0.903. Opening finding did not replicate in M762.
- M762: 119 matched pairs; geometric wall ratios 1.017 opening, 1.050 ply 10, 1.075 ply 20; late CPU 1.157. Preregistered crossover not met.
- M763: 24 repeated late states; wall/CPU state ratios 1.030/0.905, preregistered support failed. Per-call process CPU timing quantized.
- M764: 23 late states, 368 calls per arm; pooled paired/uniform wall 1.102, CPU 1.117; state geometric ratios 1.062/1.049. Wall slower in 16/23, CPU in 13/23, so the strict 60% condition was not fully met. Suggestive but not definitive average late-state cost.

## Next experiment

M765 is preregistered at `experiments/M-765_root_workload_preregistration.md`. First add opt-in per-root elapsed nanosecond telemetry to the native depth-2 evaluator and verify root mapping, schedule parity, disabled behavior, and unchanged moves. Freeze all sources before collecting on the 24 fixed ply-20 NWL23 states (local seeds 950000?950023). Determine whether expensive roots receive disproportionate visits under paired halving. Consider cost-aware halving only if both cost heterogeneity and visit concentration are supported.

External source note: `references/BAIwRC_SH-RR_transfer_2026-11-20.md`; resource-rationed successive halving is a mechanism reference, not copied code or evidence for Scrabble.

## Reproduction artifacts

- M760 raw data, audit, aggregate, erratum, disposition: `experiments/M-760_*`; runner: `mitsake/scripts/m760_run_panel.py`.
- M761?M764 scripts: `mitsake/scripts/m761_allocator_latency.py`, `m762_phase_latency.py`, `m763_late_timing.py`, `m764_late_block_timing.py`; each has source freeze, measurements, and disposition in the experiment directory.
- M759?M764 official / local seed distinction is recorded in `tasks/todo.md`.
- No tests are requested for M765 yet; its preregistration includes native correctness gates.
