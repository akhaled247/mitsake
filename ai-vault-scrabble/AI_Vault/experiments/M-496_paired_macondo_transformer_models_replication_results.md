# M496 collection failure ? seed block retired

M496 did not produce a model comparison. The initial launcher omitted `MACONDO_ONNX_RUNTIME_LIB`; Macondo defaulted to ONNX Runtime 1.17.1 and could not load the v29 model API. The collector had already recorded Mitsake's legal opening move on seed 20268358 when Macondo failed to respond. No game completed, the self-play arm never started, and no strength statistic is valid.

M496's preregistered integrity rule retires the full 40-seed block 20268358?20268397 after a missing model/runtime failure. Preserve the one-row partial turn file and preflight record; do not reuse these seeds. Source inspection identified `MACONDO_ONNX_RUNTIME_LIB` as the config key, and M497 pins it to the already frozen ONNX Runtime 1.29.1 DLL before fresh-seed collection.
