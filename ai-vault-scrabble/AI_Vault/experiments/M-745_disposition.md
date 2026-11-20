# M745 disposition: restricted double-oracle correctness failure

**Date:** 2026-11-20. **Primary family:** Search structure and endgame solving. **Outcome:** registered exact-value correctness gate failed; no Scrabble feasibility or strength evidence.

## Evidence

M745 implemented a restricted-action sequence-form solver, with exact best-response LPs against the full compiled game. Its preregistered 120-case suite used PCG64 seed 74501. Focused Tier 1 checks ran case indices 0, 59, 60, and 119 in order. Cases 0, 59, and 119 passed. Case 60, in the dense/noisy stratum, returned -1.0 against the full sequence-form value -3.0 (absolute error 2.0). Pytest continued after the failure to the remaining selected index and invalid-information test; the full suite runner was never invoked.

All registered indices 0-119 are retired. Do not rerun the failed tree, any other case in the suite, or a repaired M745 implementation on these frozen inputs. No selection, exploitability, competitive value, Macondo seed, or Scrabble fixture was opened. The result is an implementation correctness failure, not evidence that restricted double-oracle methods in general cannot work.

## Protocol note

Amendment 01 preserves the earlier unseeded development smoke performed before source freeze. It is separate from the registered cases and is not confirmation. The source freeze records the implementation actually tested. The suite was correctly stopped at the first parity failure; no code edits or criteria changes followed the failure.

## Diagnosis and continuation

The mismatch means either restricted support expansion or the full-plan best-response comparison is wrong. Static source inspection should identify likely defects before a new preregistration, but do not rerun registered cases to diagnose them. A future test must use a new hypothesis record, a new generated seed, and an independent exact oracle. The mechanism was substantively tested, so Search-family streak advances from 1 to 2. The next hypothesis must use a different primary family and follow a new three-family slate.

No default, champion, EX-182 criterion, Macondo benchmark, or ladder state changed. Next fresh Macondo seed remains 20297180.

## Artifacts

- Slate: `M-745_post_disposition_three_family_slate.md`
- Preregistration and amendment: `M-745_restricted_sequence_double_oracle_preregistration.md`, `M-745_preregistration_amendment01_pre_freeze_smoke.md`
- Freeze: `M-745_implementation_freeze.json`
- Result: `M-745_tier1_failure.json`
- Reproduction of the failed focused check only (do not rerun): from `mitsake/`, `.venv/Scripts/python.exe -m pytest tests/test_m745_double_oracle.py -q`
