# Continuation checkpoint: M745 correctness failure

**Date:** 2026-11-20. **Active goal:** improve Mitsake's general Scrabble strength under current promotion gates. **Status:** active; no blocker. Continue from repository records, not chat memory.

## Verified champion and constraints

- Champion: `champion-guarded-legacy-depth1`; production defaults and EX-182 unchanged.
- Next fresh Macondo seed: 20297180. No M745/M744 seeds or Scrabble public fixture used.
- Preserve all unrelated pre-existing work. Do not commit, push, publish, or change champion/defaults.
- Research diversity policy is active. M745 is substantive Search-family work; family streak is now Search=2. M746 must use a different primary family and begin with three distinct-family hypotheses.

## M745 result

Restricted sequence-form double-oracle preregistration: `experiments/M-745_restricted_sequence_double_oracle_preregistration.md`; three-family selection: `experiments/M-745_post_disposition_three_family_slate.md`.

The source freeze was created before the focused correctness run. Registered synthetic cases 0, 59, and 119 passed; case 60 failed exact value parity (-1 versus -3). Pytest continued through the selected case 119 and invalid-information fixture; the full suite runner never ran. Retire the complete PCG64 seed-74501 case suite 0-119. Do not rerun those cases or repair M745 on those inputs. This rejects the tested implementation, not the double-oracle family generally. The earlier unseeded pre-freeze smoke is separately preserved in `experiments/M-745_preregistration_amendment01_pre_freeze_smoke.md` and is not confirmatory.

Full disposition and reproduction reference: `experiments/M-745_disposition.md`; exact machine-readable failure: `experiments/M-745_tier1_failure.json`; source hashes/status: `experiments/M-745_implementation_freeze.json`.

## Exact next action

Create an M746 post-disposition slate with three materially distinct candidates from non-Search primary families. Compare mechanism evidence, expected information, strength potential, cost, and uncertainty. Choose and preregister before implementation or data. Do not reuse the retired M745 suite or any M744 fixtures. Only then implement/freeze the smallest safe experiment.

## Modified implementation artifacts

M745 research-only prototype and tests are in `mitsake/scrabble_engine/m745_double_oracle.py`, `m745_fixtures.py`, `scripts/m745_run_case.py`, `scripts/m745_run_tier1.py`, and `tests/test_m745_double_oracle.py`. The focused command already ran and failed; do not repeat it. Hashes in the freeze match the current files. No production integration occurred.
