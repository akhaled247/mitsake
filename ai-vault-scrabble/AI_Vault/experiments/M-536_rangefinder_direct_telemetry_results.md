# M536 direct Macondo RangeFinder telemetry

**Status:** CALLER-PATH DIAGNOSIS COMPLETE. The registered helper source patch/build and hash checks passed. No inference or strength evaluation occurred.

- Both fixed states (M532 early position and M535 later position) were called at budgets 50/100/200 with two repeats: 12 total calls.
- All 12 calls reached `PrepareFinder`, which returned `no events`. `Infer` was attempted 0/12 times; RangeFinder simulation count and elapsed time were zero; posterior size was zero. These telemetry values agreed with `LastInferenceCount()`.
- Root cause: the isolated helper reconstructs each decision from a single CGP snapshot. Pinned Macondo `cgp.ParseCGP` assigns that snapshot to `History.StartingCgp` but does not populate `History.Events`. RangeFinder therefore has no opponent move history to infer from. The later board state did not help because its trajectory was discarded at the CGP boundary.
- M532-M535 timings remain factual measurements of SIMMING_INFER_BOT invoked through the snapshot helper, but they measured ordinary simming fallback after inference preparation failed. They are invalid as evidence about inference budget execution, latency, or posterior quality. Preserve original files; this report is the retrospective correction.
- All 17 frozen hashes matched. No competitive seeds, product settings, champion, or EX-182 criteria changed.

**Next:** build a history-aware diagnostic input from the already opened M530 replay (legal move events plus exact current rack), reconstruct it with Macondo `NewFromHistory`, and verify board/score/turn/bag/rack parity before testing inference. Keep this isolated from the production helper and do not use a competitive panel until the parity and hidden-rack handling are established.
