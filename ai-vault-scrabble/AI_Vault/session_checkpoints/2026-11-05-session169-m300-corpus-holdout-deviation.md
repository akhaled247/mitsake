# Session 169 — M-300 corpus collection and test-holdout deviation

**Date:** 2026-11-05  
**Rung:** 13 remains blocked; no strength panel or promotion result.  
**Active route:** M-301 replacement held-out test collection.

## M-300 disposition

Collected the registered 35 games in eight serial batches: 19 training, 8 validation, and 8 original test. All games completed in 6,621.782s total, within the 8-hour cap and each 2-hour batch cap. The 428 decision rows passed schema validation. The collector checked Python/Rust legal candidate order on each decision. Hashes match all eight batch manifests; hidden-field audit found zero forbidden paths. No decision exceeded the 6,000ms teacher deadline.

Artifacts: [M-300 results](experiments/M-300_teacher_data_corpus_results.md), [aggregate manifest](experiments/M-300_collection_manifest.json), [integrity audit](experiments/M-300_teacher_data_corpus_audit.json), [hidden-field audit](experiments/M-300_teacher_data_hidden_field_audit.json).

## Test-holdout deviation

While composing the aggregate audit, I read label and latency counts from seeds `20265948-20265955` before any model or evaluation procedure was frozen. No model was trained or selected from the values, but the preregistered test was no longer untouched. Permanently retire those eight games from training, validation, model selection, and final evaluation. Preserve their traces and hashes as provenance only.

Registered replacement test seeds `20265956-20265963` before writing [M-301 preregistration](experiments/M-301_teacher_test_replacement_preregistration.md). Do not parse, summarize, or display replacement test contents after collection until the model, preprocessing, training procedure, and evaluation code are frozen. Next fresh seed is `20265964`.

## Exploration policy and next work

The active goal includes the owner-approved post-EX-239 exploration tools: coherent integrated packages, up to 6,000ms per Mitsake decision, 8h effort per hypothesis, 2h per five-game screen, and 4h for an eligible 20-game exploration confirm. Keep compute matched between treatment and control and record both engines' actual compute. Exploration evidence cannot clear a rung; promotion remains frozen to EX-182 and its significant-win rule. M-300 was data collection, not a strength experiment. After M-301 is sealed, preregister the offline ranker plan and do not open replacement test until all choices are frozen.

## Verification and repository state

- M-300 used the existing collector and its frozen tests; no engine or Rust code changed in this session.
- Aggregate manifest validation: 8/8 complete batches, 35/35 complete games, 428 rows, all JSONL hashes match.
- Corpus audit: every row schema-valid; exact registered seed splits; zero hidden-field paths; one teacher configuration; zero teacher decisions above 6,000ms.
- No pytest ran concurrently with Macondo collection. No commit made.
- Task routing, plan, ladder state, seed registry, and `AGENT_CURRENT.md` updated to session169.
