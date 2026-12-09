---
title: M951 PerfView ETW source-line attribution feasibility
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 PerfView ETW source-attribution feasibility (NO-GO)

Diagnostic-only. No engine, tests, capture, benchmarks, games, Macondo, official seeds, or default changes. No board/rack/word/score/game results.

## Scope

Feasibility of exclusive `generate_plays_best` / `movegen.rs` source-line attribution from one already-completed PerfView 4.0.2 ETW CPU-sample conversion. Parser evidence only; this cycle did not re-run capture.

## Tool / PDB

- PerfView **4.0.2** (`PerfView-Microsoft-4.0.2.exe`), `/CpuSampleMSec:1`, merge on.
- Configured release PDB: `mitsake/scrabble_native/target/release/scrabble_native.pdb` (present; did not resolve any movegen sample).
- Temp run: `C:\Users\abdul\AppData\Local\Temp\m951_perfview_etw_810xovq7`
- Merged ETL: **23,544,175** bytes.
- Vault CSV copy: `session_checkpoints/2026-12-07-m951-perfview-etw-source-feasibility.csv`

## Frozen cohort / calls

20 frozen M951 `independent_sampling` mid-bag public turns; 1 warmup pass; 80 recorded passes = **1,600** `best_play` / `generate_plays_best` calls.

## Count parity

Sampled vs unsampled **action-count sequence matches exactly** (shape + counts). Not a strength or keep/revert result.

## Loop timings (non-performance diagnostic)

One diagnostic pair, **not** a performance result and **not** Moves/Sec:

- unsampled recorded loop: **5.650771399959922** s
- sampled recorded loop: **5.800015200045891** s
- ratio sampled/unsampled: **1.0264112259234248**

## Conversion exit vs log

Elevated conversion log ended `[DONE 11:51:17 SUCCESS: ...]`. Intermediate/normal-user CSV exists (**2,322** bytes). PerfView conversion **process returned 1** despite that SUCCESS log and nonempty CSV. Return code alone is not conversion failure.

Capture run log ended `[DONE 11:50:02 SUCCESS: ...]`.

## CSV evidence (NO-GO)

Header `Name,Exc,Exc%,Inc,Inc%,Fold,First,Last`. **39** rows. Exclusive sample sum **37.0**. **33** rows matched unresolved placeholder patterns.

- **No** `scrabble_native` PDB/module frames
- **No** Rust movegen symbols
- **No** `movegen.rs` frames or source lines
- CSV shows kernel/`python!?` frames only

Sample volume is far too low for exclusive source attribution. Feasibility is **false**. **No** engine algorithm candidate was tested.

## Conclusion

**NO-GO** for this profiler output as exclusive movegen traversal attribution. Exclusive `generate_plays_best` source-line breakdown remains a prerequisite before selecting a new movegen candidate.
