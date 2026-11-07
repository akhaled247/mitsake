# M-299 — Teacher-action data pilot results

**Disposition:** pipeline pass; pilot cohort too small for model fitting or held-out evaluation  
**Date:** 2026-11-05  
**Seeds:** `20265916-20265920` (collection-only; consumed)  
**Rung:** unchanged; this is not a strength panel.

## Frozen protocol

Used the preregistered Rust depth-2 teacher with a 5,750ms internal cap and 6,000ms total decision deadline, cooperative move generation, 250ms finalization reserve, 12 nominal candidates / 8 nominal trials, `equity_score_union`, uniform unseen-rack sampling, `max_score` reply, legacy spread utility, and exact endgame threshold 6. The teacher label is its selected legal action, yielding pairwise chosen-versus-unchosen imitation labels; no numeric action value is claimed.

## Collection and integrity

- Five of five games completed, without truncation, in **676.112 seconds**.
- Captured **59** Mitsake decisions: seed counts were 13, 10, 13, 12, and 11.
- Recorded **1,052** legal candidate actions. All 59 teacher actions aligned to the candidate slate; materialized label output contains 59 positive chosen-action labels.
- Regenerated each candidate slate from its recorded board, acting rack, and NWL23 lexicon: **zero legality or slate-identity mismatches**.
- Hidden-information field audit: **zero leaks**. The collector serializes `PublicView` only; no opponent rack or future bag fields are present.
- Teacher decision latency: median **1,093.872ms**, p99/max **5,777.680ms**, **0/59** over 6,000ms. One decision reached the search cap; there were 33 depth-1 fallback trials.
- Raw and materialized data hashes match their manifests.

The one cap-hit decision and fallback trials are retained as diagnostics; they do not invalidate the collection because all decisions returned within the preregistered deadline and labels passed alignment checks.

## Artifacts

- Raw decision rows: [`M-299_teacher_pilot_20265916.jsonl`](traces/M-299_teacher_pilot_20265916.jsonl)
- Raw collection manifest: [`M-299_teacher_pilot_20265916_manifest.json`](M-299_teacher_pilot_20265916_manifest.json)
- Pairwise chosen-action rows: [`M-299_teacher_pilot_labeled_20265916.jsonl`](traces/M-299_teacher_pilot_labeled_20265916.jsonl)
- Labeled-data manifest: [`M-299_teacher_pilot_labeled_20265916_manifest.json`](M-299_teacher_pilot_labeled_20265916_manifest.json)
- Integrity and candidate legality audit: [`M-299_teacher_pilot_audit.json`](M-299_teacher_pilot_audit.json)
- Protocol: [`M-299_teacher_data_pilot_preregistration.md`](M-299_teacher_data_pilot_preregistration.md)

The worktree was dirty at collection time; manifest `git_revision` is HEAD only, while `collector_sha256` records the collector bytes. The full pytest suite passed before collection (513 passed, 1 skipped in 412.59s); focused M-299/audit tests passed after the deterministic label materializer was added (7 passed).

## Decision

The collection pipeline passes its integrity and timing gates. The cohort has only five independent game/seed groups and 59 decision positions, so it is insufficient for a grouped train/validation/test split or a useful fitted ranker. Do not train or make strength claims from this pilot. The five pilot games may only join a future training split after combining with a larger, independently collected cohort; they remain barred from validation, test, model selection, panels, and promotion.

Next: collect a fresh, preassigned corpus with disjoint whole-game training, validation, and test groups. Keep the official promotion court frozen on EX-182.
