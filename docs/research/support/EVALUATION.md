# Bounded evaluation of the scientific support package

**Date:** 2026-12-27 (UTC). **Scope:** deterministic local support retrieval and
evidence extraction; no Astra session benchmarking and no inference calls.

## Deterministic verification

- `scientific_support.py verify`: **OK, 0 errors, 0 warnings** across 1,466
  unique IDs, 1,466 matrix rows, 27 power rows, 14 linked transfer pairs, and 20
  pivotal cards. Checks cover evidence-ref existence, CI ordering, positive
  unit counts, power mean vs stored effect, structured-record vs matrix effect
  and CI consistency, transfer pair IDs, and duplicate IDs/cards.
- `python -m unittest docs/research/tools/tests/test_scientific_support.py`:
  **9/9 passed** on synthetic known-answer fixtures, including adversarial
  corruption probes that must be detected: missing evidence path, invalid CI
  order, zero independent-unit count, power-mean mismatch, and record-vs-matrix
  effect mismatch.
- Existing `research_evidence.py` FTS index was refreshed read-only over current
  artifacts (5,237 documents, 189 seed rows; index is a rebuildable ignored
  cache). `research_evidence.py related M1474` now returns evidence and related
  records instead of “no evidence found”.

## Sample retrieval measurements (all approximate tokens = chars / 4)

These are measured serialized output lengths on this repository, not provider
tokenizer counts and not an Astra benchmark. “Primary docs” is the sum of the
small primary per-ID closeout/results/summary/diagnostic/preregistration files
in `key_artifacts` (panels/turns/raw logs excluded).

| Task / query | Output | Measured chars | Approx tokens | Primary docs bytes / approx tokens | Reduction vs primary docs |
| --- | --- | ---: | ---: | ---: | ---: |
| Campaign briefing | `briefing` | 8,768 | 2,192 | n/a (cross-corpus synthesis) | n/a |
| Family level | `family endgame_exact --limit 5` | 1,101 | 276 | n/a | n/a |
| M1474 evidence card | `card M1474` | 1,907 | 477 | 12,652 / 3,163 | ~85% |
| M1485 evidence card | `card M1485` | 1,617 | 404 | 20,806 / 5,201 | ~92% |
| M1479 evidence card | `card M1479` | 1,300 | 325 | 10,952 / 2,738 | ~88% |
| M1474 targeted artifact excerpt | `artifact M1474 --role results_md --excerpt 1200` | 1,082 | 271 | 1,020 (single results file) | bounded excerpt (additional context selected) |
| M1474 transfer comparison | `transfer --id M1474` | 617 | 155 | linked screen/confirmation pair | one pair |
| M1474 power recalculation | `power --id M1474` | 321 | 80 | 7,138 summary JSON alone | compact numeric summary |
| M1474 contradictions subset | `contradictions` | 1,538 | 385 | 6 linked non-replicating/confirmed failure cases | bounded |
| M1461 contamination triage | `contamination --id M1461` | 667 | 167 | register/restriction context | bounded |
| M1485 implementation lookup | `implementations M1485` | 62 | 16 | script path only | 1 path |
| Support capabilities | `capabilities` | 844 | 211 | tool inventory | bounded |

For reference, existing `research_evidence.py related` returned 2,393 chars
(~598 approx tokens) for M1474 and 1,767 chars (~441) for M1485; it remains the
preferred corpus-wide FTS search/related operation. The new card adds
normalized effects, units, verdict/classification separation, transfer links,
and provenance in a comparable bounded response.

## Representative evaluation tasks (deterministic pass checks)

| Task | Result | Evidence |
| --- | --- | --- |
| Recover evidence for M1474 | Pass: card contains MP 0.0041667, CI [-0.1, 0.10833], n=60 clusters/120 games per arm, verdict `confirmation_failed`, original refs | `card M1474 --json`; matrix row |
| Compare screen vs confirmation | Pass: M1473→M1474 pair shows screen +0.05 vs confirmation +0.00417 and confirmation failure; M1417→M1418, M1451→M1460, M1466→M1468 also listed | `transfer --id M1474`, `contradictions` |
| Find strongest contradictory evidence | Pass: contradictions command returns 6 linked non-replicating cases with original refs and descriptive caveat | `contradictions` |
| Recalculate effect/uncertainty | Pass: M1474 recomputed cluster mean matches stored effect (`abs diff < 1e-12` in verification); normal-approx CI/MDE and required-n approximations surfaced without replacing bootstrap CI | `power --id M1474`; `verification_report.json` |
| Check whether a failed mechanism is “disproven” | Pass: card preserves competing interpretations (“non-confirmation is not proof of zero effect”, selection/proxy/config explanations) | `card M1474`; `CURRENT_BRIEFING.md` |
| Locate existing implementation surface | Pass: M1485 lookup returns `mitsake/scripts/m1485_phase_softmax_reply_local_diagnostic.py` | `implementations M1485` |
| Recover foundational contamination context | Pass: M1461 marked known lifted restriction history; surface-overlap and unknown-reachability items listed without automatic invalidation | `contamination --id M1461` |
| Recover interrupted/request handoff | Pass: idempotent request create/list/show/update with response envelope; no false delivery claim | `test_handoff_request_idempotency_and_response_schema` |
| Verify extracted values against source | Pass on fixture clean/adversarial tests and live `verify`; M1474/1460/1485 matrix values match structured records/summaries | `verify_support`; tests |

## Limitations / what is not claimed

- Approximate token counts use chars/4 only for reproducible sizing; actual
  tokenizers differ.
- Sample retrieval reductions are not universal; sparse historical records may
  have very small primary files, and Level 4 original artifacts remain
  necessary for consequential questions.
- This evaluation does **not** measure Astra-specific efficiency, causal
  decision quality, or a provider allowance formula. No Astra comparison was
  run; that requires an owner-authorized small evaluation if desired.
- Extraction coverage is strong for structured recent records and variable for
  older prose/registry-only records; `extraction_confidence` and `missing_fields`
  expose this rather than filling gaps by inference.
- Historical prose occasionally contains encoding mojibake; original bytes are
  preserved and excerpts are traceable to their source path.
