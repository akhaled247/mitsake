# M496 technical preflight addendum ? ONNX Runtime path

Before any M496 game started, the initial launcher failed to set the Macondo configuration environment variable `MACONDO_ONNX_RUNTIME_LIB`. Macondo therefore loaded its bundled/default ONNX Runtime 1.17.1, which rejects the v29 model API used by the frozen transformer. This was a launcher setup failure: zero games started, zero seeds were consumed, and no strength data exists.

Source inspection of Macondo v0.13.9 `config/config.go` confirms the setting binds `onnxruntime-lib` from `MACONDO_ONNX_RUNTIME_LIB`. Before collection, set it to the already frozen `.tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll`. This only makes the preregistered pinned runtime available; model, seeds, algorithms, and analysis remain unchanged. The original failed preflight is retained in `M-496_model_runtime_preflight_attempt.json`.
