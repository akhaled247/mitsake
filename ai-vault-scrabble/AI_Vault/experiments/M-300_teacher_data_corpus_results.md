# M-300 — Grouped teacher-action corpus results

**Disposition:** collection and row-integrity gates passed; the original test split is compromised and replaced under M-301 before final evaluation  
**Date:** 2026-11-05  
**Seeds:** training `20265921-20265939`, validation `20265940-20265947`, retired test `20265948-20265955`  
**Rung:** unchanged; this is not a strength panel.

## Collection

Collected all 35 registered games serially in eight batches. Every game completed, every batch manifest is complete, and the sum of batch wall times is **6,621.782 seconds** (1h 50m 22s), within the preregistered 8-hour total cap and each 2-hour batch cap. The collector used the frozen Rust depth-2 teacher, 5,750ms internal cap, 6,000ms decision deadline, and pinned Macondo v0.13.8 simming opponent.

| Split | Games | Decisions | Candidate actions | In-pool labels | Out-of-pool actions | p50 / p99 / max latency | Cap-hit decisions | Depth-1 fallback trials |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Training | 19 | 223 | 3,922 | 222 | 1 | 1,031.888 / 5,428.978 / 5,778.442 ms | 2 | 24 |
| Validation | 8 | 101 | 1,694 | 96 | 5 | 1,222.389 / 5,676.721 / 5,776.859 ms | 1 | 35 |
| Test (retired) | 8 | 104 | 1,826 | 103 | 1 | 897.770 / 3,516.834 / 3,817.954 ms | 0 | 0 |

No decision exceeded 6,000ms. Seven teacher actions fell outside the recorded candidate slate and are explicitly marked; those rows have no positive candidate label and are excluded from pairwise chosen-versus-unchosen training labels. All other decisions have exactly one positive candidate label. Training plus the M-299 training-only pilot provides 24 whole-game training groups. Validation retains eight groups.

## Integrity and provenance

- Every serialized decision passed `validate_decision_record`.
- The collector regenerated Python and Rust candidate slates at each decision; no parity or serialized slate mismatch aborted collection.
- Seed sets exactly match the preregistered split and are pairwise disjoint. All 35 game records are complete.
- The recursive hidden-field audit found **zero** opponent-rack, hidden-rack, or future-bag paths.
- All eight JSONL hashes match their batch manifests. The aggregate manifest records each batch's hash, revision, and dirty-tree state.
- All batches used one teacher configuration. M-300 remains collection only; no labels were used to fit or select a model, and no strength or rung inference is made here.

## Test-split deviation

While preparing the aggregate audit, I read test-split label and latency counts before a model/configuration was frozen. These summaries did not influence model fitting or selection, but this access violates the preregistered untouched-test condition. The original seeds `20265948-20265955` are permanently retired from training, validation, model selection, and final evaluation. They are retained only for provenance and collection-pipeline accounting.

Fresh replacement test seeds `20265956-20265963` were registered before the M-301 replacement-test preregistration. Keep their contents sealed until the model, preprocessing, training procedure, and evaluation code are frozen. Do not start model fitting before the replacement collection is complete and its artifacts are safely sealed.

## Artifacts

- [Collection preregistration](M-300_teacher_data_corpus_preregistration.md)
- [Replacement-test preregistration](M-301_teacher_test_replacement_preregistration.md)
- [Aggregate manifest](M-300_collection_manifest.json)
- [Integrity summary](M-300_teacher_data_corpus_audit.json)
- [Hidden-field audit](M-300_teacher_data_hidden_field_audit.json)
- Batch traces: `traces/M-300_{training-01,training-02,training-03,training-04,validation-01,validation-02,test-01,test-02}.jsonl`
- Batch manifests: `M-300_{training-01,training-02,training-03,training-04,validation-01,validation-02,test-01,test-02}_manifest.json`

The repository worktree was dirty during collection. Each batch manifest records `git_revision` as HEAD only, its `worktree_dirty` status, and the collector SHA-256; the revision does not identify the uncommitted worktree contents.

## Decision and next step

The collection pipeline and row-integrity gates pass. An offline ranker experiment may fit on training groups and select on validation groups after the replacement test corpus is collected and sealed. The original test split is unusable as a holdout. Any later strength panel needs a separate preregistration and fresh seeds. Exploration results remain separate from the frozen EX-182 promotion court and its significant-win threshold.
