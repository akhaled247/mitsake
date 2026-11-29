# M770 disposition: fresh M752-package confirmation

**Status:** stopped at the frozen process-integrity boundary; feasibility inconclusive; no strength or efficiency inference.

## Frozen outcome and integrity status

M770 was preregistered as a 32-cluster seat-swapped confirmation of the exact M752 package against pinned Macondo v0.13.9 SIMMING. It required at least 28 complete integrity-valid clusters and explicitly required stopping on helper CPU coverage failure, with no retries or replacement seeds.

Clusters 20297272-20297297 completed with the frozen integrity flags. Cluster 20297298 completed its panel process, but its process record reports 23 Macondo helper calls in the turn trace and only 22 helper processes observed by the CPU sampler. `macondo_helper_cpu_coverage_complete` and the corresponding CPU validity flag are false. The serial driver therefore stopped as preregistered. Seeds 20297299-20297303 were not invoked. Only 26 clusters met the integrity gate, below the frozen minimum of 28.

The panel contains outcome data, but outcomes were not opened or analyzed. No aggregate was run. The completed cluster traces and panel are retained byte-for-byte for audit, but they cannot be used to infer strength or efficiency under this preregistration. This is a measurement-integrity/feasibility failure, not an algorithm result. The specific missing helper's cause is unknown; a short-lived subprocess missed by 10 ms process-tree polling is one hypothesis, not an established explanation.

## Disposition

- Retire the entire reserved block 20297272-20297303. Do not resume, retry, replace, or analyze its outcomes.
- Preserve all M770 raw files, process records, stdout, and the integrity-only progress log.
- Keep the M752 package, champion, and production defaults unchanged. M770 authorizes no promotion or strength claim.
- Next research action: isolate helper-process census coverage under controlled child lifetimes. Compare the current polling sampler against an independent process-creation/completion census and determine whether short-lived helpers can be missed. Preregister the fixture, expected counts, CPU accounting rule, and acceptance gate before implementation changes. Only after this collector mechanism passes should a fresh, independently reserved Macondo confirmation be considered.

## Reproduction and audit

From `mitsake/`, the frozen run was launched by:

```powershell
.\.venv\Scripts\python.exe scripts/m770_run_all.py --execute
```

The run-all driver exited 1 after recording the first integrity failure. `M-770_collection_progress.jsonl` is the integrity-only execution record; `M-770_data/20297298/process_record.json` records 22 observed helpers versus 23 expected. The preregistration, seed reservation, source freeze, sampler preflight, and all raw cluster directories remain alongside this disposition. The frozen aggregator was intentionally not run because the minimum valid sample was not reached.

No source, binary, preregistration, threshold, or evaluation setting was changed during collection. No commit or push was made.

Post-stop freeze audit: 158 of 159 frozen inputs still match their recorded hashes. The sole mismatch is `docs/plan/benchmark-seeds.md`, which was updated after the runner stopped to record retirement of the M770 seed block. The M770 scripts, engine sources, native binary, lexicon, Macondo binaries, and other frozen inputs match. The freeze manifest remains unchanged as the record of pre-run hashes.
