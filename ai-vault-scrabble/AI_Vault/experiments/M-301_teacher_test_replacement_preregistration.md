# M-301 — Replacement held-out test collection

**Status:** preregistered, collection-only  
**Date:** 2026-11-05  
**Seeds:** `20265956-20265963` registered in `docs/plan/benchmark-seeds.md` before this preregistration  
**Rung:** unchanged; this is not a strength panel.

## Reason for replacement

The M-300 integrity audit read aggregate label and latency counts from its reserved test split before a model and evaluation configuration were frozen. The values were not used to fit or select a model, but the original test split is no longer an untouched final test. Retain the original artifacts for provenance and exclude all eight games from training, validation, model selection, and final model evaluation.

## Collection protocol

Collect eight fresh complete games with the unchanged M-300 Rust depth-2 teacher, public-state schema, and pinned Macondo v0.13.8 `macondo-simming` opponent. Keep the existing training seeds `20265916-20265939` (including the M-299 pilot) and validation seeds `20265940-20265947`. The replacement test seeds are `20265956-20265963`, split into serial batches of five (`20265956-20265960`) and three (`20265961-20265963`). Use no more than 2 hours per batch and 8 hours total. Set `SCRABBLE_ENGINE=rust`, preserve the 5,750ms internal / 6,000ms total teacher deadline, and use the same lexicon, candidate pool, reply model, and label schema as M-300.

## Sealing and integrity

The collector may perform its frozen row-level schema, legality, and candidate-parity checks while recording decisions. After collection, preserve files and manifests by hash but do not parse, summarize, or display replacement test labels, outcomes, candidate features, or latency distributions until the model, preprocessing, training procedure, and evaluation code are frozen. Do not use test output for debugging model behavior or choosing thresholds. If the collector reports an incomplete game, retain it and stop; register fresh replacements and amend this protocol before collection resumes.

The replacement split is collection-only and supplies no strength evidence. Any Scrabble strength screen or exploration confirm must use a separate fresh seed block registered before its preregistration. Formal rung promotion remains on the frozen EX-182 court and its existing significant-win threshold.
