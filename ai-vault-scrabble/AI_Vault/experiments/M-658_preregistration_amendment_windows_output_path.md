# M658 Stage 0 amendment: Windows-safe Macondo output location

**Date:** 2026-11-15, before corrected implementation or another collection attempt.  
**Classification:** permitted protocol/correctness repair to complete the already registered infrastructure pilot. No substantive hypothesis or gate change.

## Failure being corrected

The frozen first attempt used an absolute Windows path for autoplay `outputDir`. Macondo v0.13.8 calls `filepath.Join(outputDir, experimentID+".txt")`, then its paired-game logger uses the URL-path package `path.Dir/path.Base` on that Windows backslash path. The preserved stdout ends with:

```text
Error: open .\games-C:\GitHub\scrabble\...\M-658_stage0_data\M658-stage0.txt: The filename, directory name, or volume label syntax is incorrect.
```

The process had loaded the deterministic seed file (`n:10000`) but returned 0 before a game began. No game or turn logs were created. The old manifest reports `FAIL`; the block **20273228-20283227 is retired**. Do not retry those seeds.

## Frozen correction

For the retry, set autoplay `outputDir` to `.` and launch the executable with its working directory set to the new pilot output directory. Keep the config and seed-file paths absolute. Macondo then writes the turn log as a basename with no separator, so both `filepath.Join` and the subsequent `path.Dir/path.Base` resolve the paired logs inside the output directory on Windows. Verify exact file locations after collection.

All original gates, model-free status, 10,000-game count, eight threads, 3,600-second cap, ID-only validation, and byte/game threshold remain unchanged. Before the retry, freeze the corrected script, tests, config, fresh seed file, this amendment, and relevant Macondo binary/data/source hashes. No stdout-derived threshold or outcome criteria may change.

## Fresh retry reservation

Reserve fresh Stage 0 seeds **20283228-20293227** using the original domain-separated M658 seed derivation. One attempt only. The prior block is spent/retired despite zero completed games. If the corrected run fails any original gate, preserve artifacts, retire this fresh block, and return to the diversity slate; do not attempt a third pilot under this preregistration.
