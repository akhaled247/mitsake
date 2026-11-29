# M861 POMCP source freeze v02

**Freeze time:** 2026-11-22, after amendment 01 and before the corrected focused tests or runner. **Status:** one combined run only; v01's failed test is preserved and is not an algorithm result.

## Amendment lineage

Freeze v01's focused suite produced 3 passed / 1 failed because the test compared float `1/3` to exact rational `1/3`. The failure was preserved; the runner did not start. Amendment 01 changes only channel comparison tolerance, moves smoke-test seeds off the runner block, retires touched seed label 8610001, and reserves fresh runner labels 8611001-8611016. It does not change utility, sample budget, gates, or algorithm. See `M-861_amendment01_float_oracle_and_seed_collision.md`.

## Frozen claim and execution

The full hypothesis and gates remain in `M-861_pomcp_observation_tree_preregistration.md`. From `C:\GitHub\scrabble\mitsake`, using `.venv\Scripts\python.exe` (Python 3.13.14), run in order:

1. `.venv\Scripts\python.exe -m pytest tests/test_m861_pomcp.py -q`
2. Only if tests pass, `.venv\Scripts\python.exe scripts/m861_pomcp.py`

One combined parent wall cap: 30 seconds. Preserve full stdout/stderr, exit statuses, wall time, and hashes in `experiments/children/M-861/`. No retry or parameter tuning. If tests fail, the runner must not execute.

## SHA-256 manifest

Captured before corrected execution:

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-861_three-family_slate.md` | `951557760d68d75fe84c591ccd7532e4c926c6e68be82011d1e263bea7009455` |
| `ai-vault-scrabble/AI_Vault/experiments/M-861_pomcp_observation_tree_preregistration.md` | `eb36cc7228057c424a3e596ea48df07a9c1dbda2af8c87173fa36070647c37c2` |
| `ai-vault-scrabble/AI_Vault/experiments/M-861_amendment01_float_oracle_and_seed_collision.md` | `f4c61e809ecb6a888d662e889fd8d501e0d9351102f49897892d1fd22473f4b8` |
| `mitsake/scrabble_engine/m861_pomcp.py` | `d5356afd04d6f10eb2096b6a8b4bbe0ba07a7b164f5c0182534e9379f893e7e9` |
| `mitsake/scripts/m861_pomcp.py` | `13917fa8c5da9d6f020b78bf23d6c89121aac40304cfd5968404273a52975e25` |
| `mitsake/tests/test_m861_pomcp.py` | `e8d844d01957caaa996f8a399a7b6b37df07bd287b898374070a4f97a9f3081e` |

## Independent-oracle notes

The oracle independently specifies all channels with rational probabilities, enumerates hidden-state/observation joint masses for each possible guess, and derives the root action values. The runner checks the treatment channel against that rational specification within the preregistered `1e-15` representation tolerance. Treatment history keys contain observations only. The control's hidden-state key is explicitly test-only. No source code is copied from POMCP references.
