# M814 disposition: asset-free helper launch passed

**Outcome:** all registered M814 gates passed on a requested Colab T4; cleanup was confirmed. Runtime/correctness infrastructure only. No CGP, lexicon asset, game, match, seed, strength result, or promotion.

## Results

- The exact M812 source-only Macondo archive verified at SHA-256 `7d0882eb05e01f4642121b53f14f16005c330551d33abacd87df25e9c35404d6` (220 files). The M814 Mitsake runtime archive contained 126 `.py` files only, 293,395 bytes, SHA-256 `365b3e57f86dce50673ff41a6c170fe5156cf4b2231c79a316d1e5984a6aa491`; every path and payload hash matched its manifest.
- Requested GPU was Tesla T4, 15,360 MiB. Go 1.27.2 resolved Macondo v0.13.9 to the packaged local source directory and built the context-bound helper with CGO disabled. No Macondo module download occurred. The build downloaded ordinary Go dependencies (including `word-golib`); this was not a Macondo module/data fetch.
- A single no-argument helper launch, with `CGP_FILE`, `MACONDO_DIR`, `DEFAULT_LEXICON`, and `MACONDO_BOT_SEED` removed, returned status 1 and the expected `CGP_FILE env or first argument required` diagnostic in 0.0113s. It emitted no stdout; POSIX telemetry recorded matching output hashes, lifecycle timestamps, 0.005209s kernel and 0.002083s user CPU, no timeout, and no CPU-limit trigger.
- Helper binary SHA-256: `873f0aa957bce1d074238cccee2a2eb60e1a60fde6e75f83085afc95b9827f57`. Colab cleanup confirmed. Result, trace, build log, notebook log, and source hashes are preserved under `external_runs/M814/` and `experiments/M-814_source_freeze.json`.

## Interpretation and limits

This verifies the narrow connection between the source-only helper build and M813's Linux process telemetry. The helper exited at its required-input guard; it did not initialize a game, load Macondo data, exercise panel behavior, or demonstrate process-tree accounting. Thus full zero-game panel/runtime readiness is still open. The result does not resolve whether project NWL23 rights cover ephemeral Colab processing. No official seed was reserved; seed 20297485 remains unreserved. M794 is still the latest valid competitive screen and failed its advancement gate; champion and defaults are unchanged.

## Next

Resolve the existing NASPA/NWL23 developer-license scope for ephemeral cloud processing from project records or owner clarification. Until then, keep NWL23/derived lexicon assets local and do not reserve or invoke seed 20297485. Continue only asset-free checks if independently useful.
