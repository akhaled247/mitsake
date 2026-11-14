# M-417 — Project-owned grouped spatial-target corpus expansion

**Status:** preregistered collection only  
**Date:** 2026-11-11  
**Purpose:** Increase independent training/validation game groups for a follow-up learned spatial evaluator feasibility study after M-416 failed to show signal on 19 training and 8 validation groups. This is data collection, not model fitting, a strength panel, or promotion evidence.

## Falsifiable feasibility question

Can the frozen M-300 teacher/schema produce a fresh 90-game corpus with disjoint 60/15/15 train/validation/test groups, within the historical 8-hour collection effort ceiling, while preserving candidate legality, action labels, and public-information-only rows?

The M-300 measured training collection rate was 205.8s/game. At that rate 90 games require about 5.15 hours, excluding setup and post-collection audits. The corpus is still small relative to the 36-million-position author-reported transformer result that motivated the spatial target; this expansion is a bounded information-gain step, not an attempt to reproduce that scale.

## Frozen population and split

Use 90 fresh NWL23 `macondo-simming` games from pinned Macondo v0.13.8, with the exact M-300 Rust teacher settings and row schema. Full game groups are disjoint by seed and frozen before collection:

| Split | Seeds | Games | Batches |
|---|---|---:|---:|
| Training | `20267165–20267224` | 60 | `training-01` through `training-12`, five games each |
| Validation | `20267225–20267239` | 15 | `validation-01` through `validation-03`, five games each |
| Test | `20267240–20267254` | 15 | `test-01` through `test-03`, five games each |

The new test traces and per-batch manifests are sealed at collection. The collector may compute and record an automatic integrity hash while writing the collection manifest; that hash is metadata only. Do not otherwise read, audit, summarize, or use test labels before a separate model/training/evaluation protocol is frozen. M-301's replacement test remains independently sealed. The aggregate run status can be confirmed from the collector's final stdout; do not inspect per-test manifests.

## Frozen collector and resource controls

Use `mitsake/scripts/m417_teacher_data_corpus.py`, a clean project-owned copy of the M-300 collector with only collection ID, seed/batch table, and artifact names changed. Teacher: Rust depth 2; 5,750ms internal cap; 6,000ms full decision deadline; cooperative movegen; 12 candidates, 8 trials; `equity_score_union`; uniform unseen-rack model; max-score reply; legacy spread utility; exact endgame threshold 6. Macondo opponent: pinned v0.13.8 `macondo-simming`; lexicon NWL23.

Run serially. Each five-game batch has a 7,200s internal wall cap. Whole-collection effort has an 8-hour wall cap. The collector flushes each validated row and stops at the first incomplete/failed batch. No retries, replacements, or seed substitutions. If any batch fails or the whole cap is reached, preserve partial artifacts, mark the complete seed block retired, and make no model/strength inference from the incomplete cohort. No background duplicate collector.

## Collection gates

Collection succeeds only when all 18 batches report complete and all 90 game groups complete. The collector must validate each public decision row, regenerate Python and Rust candidate slates with exact parity, preserve chosen-action labels, and record every row. After a successful collection, run an M417 audit that reads only the 75 training/validation games: verify hashes, group disjointness, row schema, action alignment, recursive absence of opponent-rack/private-rack/future-bag fields, reconstructable opponent spatial transitions, and source provenance. The audit must not open any test path. Test integrity is protected by whitelist-only tooling, not by reading test rows.

Predeclared collection facts: report games, decision rows, latency, cap/fallback counts, reconstructable training/validation transitions, target-cell totals, exact trace hashes, and wall time. Do not train or select a model under M-417. A later model study must have its own preregistration and must use training for fit and validation once; keep the new 15-game test sealed until model, features, optimization, metric, and analysis code are frozen.

## Stop, promotion, and integrity boundaries

No Mitsake production defaults, champion registry, EX-182 court, or engine source changes. No playing-strength inference, Macondo ladder claim, or model deployment. The only registered seeds are the corpus block above. The following strength-experiment seed after this reservation is `20267255` unless a later preregistration reserves it first.
