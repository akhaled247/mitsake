# M505 runner version-label correction

All four segment result JSON files record `opponent_version` as `v0.13.8+NWL23.kwg+cgp-bot`, the EX043 script's built-in fallback label. The launch did not set `EX043_OPPONENT_VERSION`, so this metadata field is inaccurate.

The engine process itself used the frozen M505 paths. The segment commands explicitly selected `.tools/macondo-v0.13.9/macondo.exe` and the frozen cgo-1p2 helper; `MACONDO_DATA_PATH` selected the v0.13.9 data directory. SHA-256 verification matched the M505 freeze for the Macondo executable (`25d0cca6...e070`), helper (`7cae5b03...2169`), transformer model (`0f7f5906...a545`), and ONNX Runtime (`69661b4c...e8b`). The frozen release tag/commit are v0.13.9 / `8a2a24b`.

This is a result-labeling defect, not a binary or model version mismatch. Preserve the raw segment JSON as emitted. Interpret the actual opponent as the frozen v0.13.9 `FAST_ML_BOT` with `macondo-tf`; include this deviation alongside the aggregate. No scores or evaluation criteria are changed.
