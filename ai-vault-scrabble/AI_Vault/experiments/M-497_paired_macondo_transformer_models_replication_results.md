# M497 collection failure ? seed block retired

M497 did not produce a model comparison. Even with `MACONDO_ONNX_RUNTIME_LIB` set in the launcher, Macondo reported that it had loaded ONNX Runtime 1.17.1 and could not support the v29 transformer model API. The collector had recorded Mitsake's legal opening move on seed 20268398 before Macondo failed. No game completed and the self-play arm did not start.

Under the preregistered integrity rule, retire the full M497 block 20268398?20268437. Keep the partial opening trace; do not reuse the seeds. The environment binding did not select the frozen DLL as expected, so do not launch another model panel until the helper's effective runtime path is diagnosed with a technical probe. No strength estimate is valid.

## Root cause addendum

The variable in the first M497 preregistration was misspelled. Macondo's Viper key `onnxruntime-lib` maps to `MACONDO_ONNXRUNTIME_LIB`, not `MACONDO_ONNX_RUNTIME_LIB`. A standalone Go config probe resolved the pinned 1.29.1 DLL using the correctly spelled variable. No game was run in this probe. M497 remains retired; this diagnosis applies only to a fresh M498 reservation.
