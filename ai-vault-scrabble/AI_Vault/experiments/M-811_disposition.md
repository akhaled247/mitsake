# M811 disposition: partial build pass, helper dependency/scope failure

**Outcome:** failed as a complete preflight; no competitive run. **Promotion:** none. No seeds reserved or consumed; champion and defaults unchanged.

## Findings

- The source archive was integrity-checked on the requested T4: 162 files, SHA-256 `d24fb7a9f79f681c374c96eb1ec74db76bac974fea587d1ed96e8304e7535734`; the archive path/hash manifest matched and no forbidden path or binary/lexicon extension was present.
- Colab host was Python 3.13.16, Tesla T4 15,360 MiB, driver 580.82.07, with CPU affinity 2. Go 1.27.2 and Rust/Cargo 1.99.0 installed from pinned official toolchains.
- Maturin release build succeeded; `scrabble_native` imported; EX-043 `--help` succeeded and exposed `--search-bagless-horizon-endgame`.
- The helper did **not** build against the public Macondo v0.13.9 module: `main.go` requires the context-bound fork's `bot.InferenceDiagnostics` and `BotTurnPlayer.LastInferenceDiagnostics` APIs. This is a dependency-source mismatch, not evidence against the panel or bagless algorithm.
- The Go build automatically fetched the Macondo module, including its `data/` tree, despite M811's frozen asset-exclusion scope. Local inspection of the exact v0.13.9 module cache shows 17 files / 29,935,886 bytes under `data/`, including two `.onnx` model files. Those files were therefore present in the transient Colab runtime. The plugin confirmed the runtime was stopped and cleanup succeeded. No project NWL23/KWG/KLV2 file or game/seed artifact was uploaded or used.

## Classification and handling

The Linux Python/Rust/CLI mechanism passed. The end-to-end hypothesis did not pass because the helper dependency was not the pinned context-bound source. The first combined attempt lost its kernel connection and produced no build result; the corrected attempt completed and isolated the helper failure. Separately, implicit Go module resolution violated the registered transfer allowlist. Treat M811 as **failed protocol/dependency preflight**, not a strength experiment and not a strategic falsification. Do not repeat the command that allows Go to fetch Macondo implicitly in Colab.

## Reproduction artifacts

- `external_runs/M811/m811-source.zip`
- `external_runs/M811/m811-source-manifest.json`
- `external_runs/M811/m811_result.json`
- `external_runs/M811/m811_build.log`
- `external_runs/M811/m811_probe.json`
- `external_runs/M811/mitsake-m811-linux-preflight-retry-log.ipynb`
- `external_runs/M811/mitsake-m811-linux-preflight-log.ipynb` (initial connection loss)

The Go toolchain SHA-256 was checked against official Go release metadata: `ecbadb99091a3f46e31f5f934b068b1864eafa7995211b39eaddf76996045fe5`.

## Continuation

Before any further cloud compile, preregister a new source-only dependency experiment. Build the Macondo dependency from an explicit, hashed Go-source allowlist with all `data/`, model, lexicon, binary and test-fixture assets omitted; apply only the minimal context-bound changes needed by the helper; audit the final archive on both sides; and prevent Go from fetching a replacement Macondo module. If that source-only build cannot compile without excluded assets, stop the cloud path and resolve project rights before proceeding. Keep official seed 20297485 unreserved until helper/runtime and NWL23 cloud-use gates both pass.
