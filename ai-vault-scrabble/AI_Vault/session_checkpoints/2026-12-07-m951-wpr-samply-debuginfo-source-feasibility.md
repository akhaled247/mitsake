# M951 WPR + Samply release-with-debuginfo source-attribution check

## Verdict

**NO-GO for source attribution; diagnostic only.** A WPR CPU trace sampled the exact workload process, but no sample stack contained an instruction in the loaded `scrabble_native` extension. A separately compiled, optimized release extension with full debug info and a matching PDB did not change that. This is evidence that this ETW/Samply path did not sample the native extension in this capture; it is not evidence that the movegen code was idle or a performance result.

## Procedure and integrity

- Used the frozen M951 20-position workload through `scrabble_native.best_play`, the production `generate_plays_best` bridge.
- Workload: 1 warmup and 80 recorded passes; 1,600 calls; action-count sum **1,678,800**. WPR run PID **6172**; workload exit 0.
- Built a separate release extension with `CARGO_PROFILE_RELEASE_DEBUG=2` and `CARGO_TARGET_DIR` under `%TEMP%`; the resulting PDB was **28,143,616 bytes**. The temporary package loaded from `%TEMP%`, its PDB GUID+age matched its `.pyd`, and the ordinary `target/release` DLL/PDB were unchanged.
- Captured with `wpr -start CPU -filemode` / `wpr -stop`; both returned 0. ETL was copied to a user-owned temp file, imported by Samply **0.13.1** with `--symbol-dir` pointing at the temporary PDB directory, and parsed locally. WPR is idle. No profile or trace was uploaded.

## Result

- Profile size: **1,135,800 bytes** compressed; **10,175,097 bytes** decompressed.
- WPR ETL: **158,334,976 bytes**.
- Workload PID samples: **88**, weight **11,425**. The `.pyd` appears in the profile module table and the build PDB identity matches.
- `.pyd` sample frames: **0**; Rust symbol frames: **0**; `generate_plays_best` frames: **0**; `movegen.rs` frames/lines: **0**.
- Classification: **PID sampled; extension not sampled**. There were no unresolved `.pyd` frames to symbolize, so this result does not diagnose a PDB-symbol lookup failure.
- Initial non-debug WPR/Samply capture reached the same conclusion: 86 workload-PID samples and zero `.pyd` frames despite the matching release PDB.

## Next step

Stop trying to obtain movegen source attribution from these system-wide Windows ETW profiles. Use the existing opt-in Rust profiling path: `generate_plays_best_profiled` currently splits dedup and scoring from a broad `remaining_traversal_ns`, while the more detailed sampled occupied-cell, empty-cell, and terminal-record timers exist only on the separate `maxscore-profile` diagnostic. Extend the diagnostic-only best-play path to attribute exclusive traversal time to recursion overhead, terminal callback work, placed-stack/rack operations, and occupied/empty trie work. Keep it opt-in and verify output parity against ordinary best-play before drawing component conclusions.

Temporary artifacts are retained only under `%TEMP%\m951_wpr_samply_21b94b82` and `%TEMP%\m951_wpr_debuginfo_04c4ae8d`; the large ETLs and generated profiles are intentionally not checked into the repo.

No algorithm or default changed. No tests, games, seed reservation, `benchmark.py`, or commit were run for this diagnostic.
