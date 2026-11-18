# M660 Colab handoff diagnostic preregistration

**Date:** 2026-11-15. **Purpose:** protocol repair only; not a training or model experiment. Following the v14 pre-execution failure, verify that the Colab connector actually executes an uploaded local Python script and returns an explicitly requested artifact before any M660 labels or long training job are sent.

## Frozen treatment and prediction

Run `M-660_colab_handoff_probe.py` alone in one T4 Colab session, with no input files, packages, Mitsake source, training/validation/test data, or secrets. The script writes an entry marker immediately, then writes a completion JSON and prints a completion sentinel. Request `/content/M660_handoff_probe_completed.json` as a downloaded output. Frozen source SHA256: `6cfde9940ebf37e3adb8fe37961ed973f4d4fd1115259465611fa1e52d7864af`. Session name: `m660-handoff-probe-20261115-a`; requested timeout: 300 seconds.

**Prediction:** a correctly routed run creates both markers, the downloaded completion JSON contains probe ID `M660-HANDOFF-20261115-A` and event `ENTRY_COMPLETE`, notebook history records execution, and the T4 session is cleaned up.

## Gate and falsification

Pass only if the exact frozen script is observed in remote execution, the completion sentinel/artifact matches the frozen probe ID, the requested artifact is recovered locally and hashable, and no Colab assignment remains after tool completion. Missing execution evidence, missing/mismatched output, timeout, or unconfirmed cleanup is a protocol failure; no training run follows. Do not retry on this probe ID or reinterpret partial artifacts as success.

No model data or labels are accessed. No strength, family-streak, seed, promotion, or default claim follows.

## Reproduction

Use the `mcp__colab_gpu__colab_gpu_run` tool with `gpu=T4`, `scriptPath` set to this file, the frozen session name and 300s timeout, `outputs=[{remotePath:'/content/M660_handoff_probe_completed.json', localName:'M660_handoff_probe_completed.json'}]`, and a fresh output directory under `M-660_handoff_probe_output/`.
