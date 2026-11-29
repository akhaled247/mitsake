# M812 disposition: context-bound helper builds from source-only dependency

**Outcome:** preregistered source-only Linux build passed after correcting one runner path error. Infrastructure only; no match, game, seed, strategic inference, or promotion.

## Frozen protocol and source audit

- Package contained exactly 220 allowlisted files: 211 non-test Macondo Go files, helper source/module files, seedable frand source/license, Macondo `go.mod`, `go.sum`, and `LICENSE.md`.
- Local byte audit against public Macondo v0.13.9 found exactly two modified non-test Go files in the context-bound source: `ai/bot/bot_player.go` and `ai/bot/elite.go`.
- Archive SHA-256: `7d0882eb05e01f4642121b53f14f16005c330551d33abacd87df25e9c35404d6`; all 220 file hashes matched the allowlist remotely.
- Archive and extracted tree contained no `data`, `testdata`, `test`, fixture, model, lexicon-asset, binary, or compiled-object paths/suffixes. Macondo GPL `LICENSE.md` was included.
- The first run failed because the relative local replacement path was one directory too shallow. No source or scope was changed; the path was corrected and the same archive/hash rerun.

## Remote build

- Requested GPU and observed hardware: Tesla T4, 15,360 MiB, driver 580.82.07; Linux x86_64; two CPUs in affinity.
- Pinned compiler: Go 1.27.2 Linux AMD64, archive SHA-256 `ecbadb99091a3f46e31f5f934b068b1864eafa7995211b39eaddf76996045fe5`.
- `go list -m -json` resolved `github.com/domino14/macondo v0.13.9` to the extracted local source directory. The build log contains no Macondo module download; Go resolved other helper dependencies through the module mirror using the frozen helper checksums.
- CGP helper compiled with `CGO_ENABLED=0`, `-p 2`, and `-mod=readonly`. Binary SHA-256: `c7cad4ea9a4a733d4441daa38c28189e325da4bb2c99f41d20f1218ff476706f`. The executable was not invoked.
- Colab runtime cleanup was confirmed.

## Interpretation and limits

The helper's context-bound diagnostic API dependency can be built on Linux from source while excluding Macondo `data/` assets and preventing implicit Macondo module resolution. This closes only the source-build compatibility gate. It does not establish that the licensed NWL23 word list or Macondo lexicon assets may be processed on Colab, does not establish cross-platform panel runtime or helper CPU/lifecycle telemetry, and is not competitive evidence. No NWL23 file, game, or seed was uploaded or used during M812. M794 remains the latest valid competitive screen and missed advancement; official seed 20297485 remains unreserved; champion/defaults unchanged.

## Artifacts and reproduction

- `experiments/M-812_source_only_macondo_helper_build_preregistration.md`
- `external_runs/M812/m812-source-only.zip`
- `external_runs/M812/m812-source-only-manifest.json`
- `external_runs/M812/m812_result.json`
- `external_runs/M812/m812_build.log`
- `external_runs/M812/m812_attempt1_result.json` and corresponding build log/notebook
- `external_runs/M812/mitsake-m812-source-only-build-retry-log.ipynb`
- Local packaging: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m812_package_source_only.py`
- Remote source-only build was run with the Colab GPU Workbench T4 runner and the paths above; its input paths/hashes are in the JSON manifest.

## Next

Find authoritative project records of the existing NASPA developer license or obtain owner clarification before uploading NWL23 or derived lexicon assets. Meanwhile continue asset-free runtime and telemetry preflight. Do not reserve or invoke seed 20297485 until those gates and the no-game zero-seed preflight pass.
