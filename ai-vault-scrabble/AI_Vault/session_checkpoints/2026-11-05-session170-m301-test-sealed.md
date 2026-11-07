# Session 170 — M-301 replacement test collected and sealed

**Date:** 2026-11-05  
**Rung:** 13 remains blocked; no strength panel or promotion result.  
**Active route:** M-302 offline ranker preregistration.

## M-300 and holdout deviation

M-300 collected all 35 registered games in eight complete batches (6,621.782s total). Row schema validation, per-decision Rust/Python candidate parity, batch hashes, and hidden-field audit passed. During the aggregate audit, I read label and latency aggregates from its original test split `20265948-20265955` before model freeze. No model was trained or selected using those values, but the split is retired permanently from training, validation, model selection, and final evaluation. See [M-300 results](experiments/M-300_teacher_data_corpus_results.md).

## M-301 replacement test

Registered `20265956-20265963` before preregistration. The two batches completed 8/8 games and 96 decision records in 1,205.583s total. Collector output included only completion counts and hashes. The JSONL contents were not parsed or reviewed for labels, candidate features, latency, or outcomes. Batch hashes:

- `M-301_test_replacement_01.jsonl`: `ab05ad0f821deb66804abadf58bdf32c03630a6fd0c441c525a45e04e44a3ef4`
- `M-301_test_replacement_02.jsonl`: `a9feb8e3f2445de2658ef26df5c5f8ecadbf9389628cc01b3a6c1f03bd4ef783`

Manifest and summary: [M-301 collection manifest](experiments/M-301_collection_manifest.json), [M-301 results](experiments/M-301_teacher_test_replacement_results.md). Keep replacement files sealed until M-302 freezes the model, preprocessing, training procedure, and evaluation code. Next fresh seed is `20265964`.

## Post-EX-239 exploration policy

The active goal already includes the owner-approved exploration allowance: integrated hypotheses, up to 6,000ms per Mitsake decision, 8h effort per hypothesis, 2h per five-game screen, and up to 4h for an eligible paired 20-game exploration confirm. M-300/M-301 were collection tasks, not strength trials. Apply the expanded policy to the next strength hypothesis and keep compute matched and reported. Exploration remains discovery evidence; formal promotion is still frozen on EX-182.

## Verification and state

- No engine or Rust code changed in this session; no pytest was run alongside Macondo collection.
- Replacement test review was limited to batch completion metadata and SHA-256. The JSONL rows remain sealed.
- Updated the seed registry, M-300/M-301 results, task route, plan, ladder state, and `AGENT_CURRENT.md`.
- Rung 13 remains blocked. No commit made.
