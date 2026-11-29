# M849 disposition: protocol-invalid fixture and Tier-1 resource stop

**No objective or strength inference.** The Tier-1 test did not produce solver output, and Tier 2 was not authorized.

## Attempt record

- Attempt 01 used a Rust test selector that matched no tests; the process exited zero after reporting 0 tests. This was not counted as a passing test.
- Attempt 02 corrected the selector and selected one test, but embedded Python failed to import `encodings` because `PYTHONHOME` was not set. The test body did not start.
- Attempt 03 used the verified Python base prefix and selected the registered test. The test remained inside the exact recursive oracle until the frozen 60-second deadline; the parent terminated and reaped the child. There was no output beyond `running 1 test`.

A post-run source audit also found a protocol violation: the implementation reused M846's in-memory fixture/trie, despite M849 requiring a newly constructed fixture. This invalidates the fixture provenance independently of the timeout. The frozen 60-second limit is not extended. Preserve all three attempts, amendments and source freezes; do not rerun this code or fixture.

## Disposition

M849 provides no evidence that terminal spread and terminal win/loss utility choose different actions. The failure combines fixture provenance and exact-oracle cost; it does not falsify the utility hypothesis. Any future work needs a newly preregistered mechanism with a fresh fixture and a bounded independent oracle.

No fresh roots, seeds, NWL23 corpus, Macondo, cloud, official benchmark, champion/default change, or promotion occurred. The test-only code remains unpromoted in the dirty workspace.

Artifacts: preregistration `M-849_exact_endgame_utility_preregistration.md`; attempt logs under `M-849_children/`; amendments 01-02; frozen source revisions 01-03. See `M-849_results.json` for full status.
