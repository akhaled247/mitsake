# Checkpoint: M811 Linux build preflight

M811 failed as a complete preflight. On the requested Colab T4, source archive verification passed (162 files, SHA-256 `d24fb7a9f79f681c374c96eb1ec74db76bac974fea587d1ed96e8304e7535734`), Python 3.13.16/Rust 1.99.0/Go 1.27.2 were available, the maturin release extension built/imported, and EX-043 help exposed the M810 flag. The CGP helper failed to compile against public Macondo v0.13.9 because its source needs two APIs from Mitsake's context-bound Macondo fork.

Critical protocol finding: Go module resolution downloaded Macondo's module `data/` tree, which M811 had excluded. The exact module cache contains 17 data files (29,935,886 bytes), including two ONNX models. The plugin confirmed the transient Colab session was stopped and cleanup succeeded. No project NWL23 files, games, or seeds were uploaded/used. Do not repeat implicit Go resolution in cloud. This is a dependency/protocol failure, not a strategic result.

Next: preregister a source-only Macondo dependency package with explicit path/hash allowlist, applying only the context-bound helper API changes; exclude `data/`, model, lexicon, binary and test fixtures; verify there is no network fetch of Macondo during remote compilation. If excluded files are required, stop and resolve rights before cloud transfer. M794 remains latest valid competitive screen and missed advancement. Official seed 20297485 remains unreserved. Champion/defaults unchanged.

Artifacts: see `experiments/M-811_disposition.md` and `external_runs/M811/`.
