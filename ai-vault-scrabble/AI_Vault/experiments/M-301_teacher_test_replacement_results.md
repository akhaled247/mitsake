# M-301 — Replacement held-out test collection results

**Disposition:** replacement test collection complete; contents sealed  
**Date:** 2026-11-05  
**Seeds:** `20265956-20265963`  
**Rung:** unchanged; collection only, not a strength panel.

Collected all eight registered games in two serial batches using the M-300 frozen Rust teacher and collector. Both batches completed under their 2-hour wall caps and the combined 1,205.583 seconds was under the 8-hour total cap. The collector applied its row schema and candidate legality/Rust-Python parity checks while writing. No model was trained or selected from this data.

The replacement test files were not parsed for labels, candidate features, latency, or outcomes. Only the batch completion summaries and file hashes were retained. Keep both files sealed until the model, preprocessing, training procedure, and evaluation code are frozen.

| Batch | Seeds | Games | Decisions | Wall time | SHA-256 |
|---|---:|---:|---:|---:|---|
| M-301 test 01 | `20265956-20265960` | 5 | 58 | 830.179s | `ab05ad0f821deb66804abadf58bdf32c03630a6fd0c441c525a45e04e44a3ef4` |
| M-301 test 02 | `20265961-20265963` | 3 | 38 | 375.404s | `a9feb8e3f2445de2658ef26df5c5f8ecadbf9389628cc01b3a6c1f03bd4ef783` |

The M-300 original test split `20265948-20265955` remains retired from model use because its aggregate labels/latencies were read before model freeze. These fresh groups replace it as the final held-out split. No strength inference or rung decision follows from collection.

## Artifacts

- [M-301 preregistration](M-301_teacher_test_replacement_preregistration.md)
- [M-301 manifest](M-301_collection_manifest.json)
- Sealed data: `traces/M-301_test_replacement_01.jsonl`, `traces/M-301_test_replacement_02.jsonl`
- Per-batch manifests: `M-301_test_replacement_01_manifest.json`, `M-301_test_replacement_02_manifest.json`
