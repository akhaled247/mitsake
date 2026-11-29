# M814 preregistration: asset-free Linux helper launch through POSIX telemetry

**Primary family:** Runtime, correctness, and measurement infrastructure. **Substantive family streak:** unchanged. Registered before packaging the Python runtime source or launching the helper. No game, lexicon asset, match, or seed.

## Hypothesis

The M812 source-only Macondo v0.13.9 helper can launch on Linux through the M813 POSIX telemetry wrapper and fail fast with its required-CGP-input diagnostic before loading any Macondo data/assets. The wrapper should record nonzero status, output hashes, wall time, lifecycle fields and nonnegative per-process CPU.

## Frozen inputs and operation

- Reuse the exact M812 source-only archive and manifest (SHA-256 `7d0882eb05e01f4642121b53f14f16005c330551d33abacd87df25e9c35404d6`) without rebuilding its contents.
- Create a separate allowlisted archive containing only Mitsake `scrabble_engine/*.py` source for importing `_run_traced_helper`; hash every file and the archive. Exclude all lexicon directories/files, Macondo data/models, binaries, matches, seeds, and `.git`/build outputs.
- On requested T4, verify both archives, build the helper against the local packaged Macondo source replacement with Go 1.27.2/CGO disabled, then invoke the helper with no arguments and with `CGP_FILE` unset through `_run_traced_helper`.
- The expected child response is the helper's missing-CGP-input diagnostic and a nonzero return, produced before any lexicon/config/game initialization. Do not provide a synthetic CGP. No other helper invocation is allowed.
- Require Macondo module resolution to remain local and no Macondo data path in extracted files. Download compact result/log and confirm runtime cleanup.

## Pass criteria and stop rules

Pass only if source hashes/denylist pass, the helper builds without remote Macondo resolution, its no-input launch returns the expected diagnostic, telemetry has valid process/lifecycle/hash fields and nonnegative CPU, and cleanup is confirmed. Any data access/fetch, unexpected diagnostic, trace mismatch, or cleanup uncertainty is a fail/stop. No panel, game, seed, or strength inference.

## Provenance and limits

M812 demonstrated source-only build of the context-bound helper; M813 demonstrated synthetic POSIX telemetry. M814 tests their narrow runtime integration. Even a pass does not authorize NWL23 cloud processing or establish full Macondo panel/runtime readiness. Keep official seed 20297485 unreserved until project license scope and the full zero-game panel preflight pass.
