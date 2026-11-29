# M872 source freeze v01 ? reservation-bound seed guard

**Frozen:** 2026-11-22, before focused tests. Seedless; no Scrabble games or reserved game labels are used. This freeze covers the selected three-family slate, preregistration, isolated implementation, focused tests, and project test configuration. The implementation has no nonstandard runtime imports.

## Falsifiable claim

A stale schedule is rejected at guard construction before any injected game factory can run. Unknown-stage, out-of-range, duplicate, and already-consumed slots are rejected before a second factory call. Every reserved stage/seed slot may be consumed once; a failed factory call still consumes its slot. Any rejection-control leak or accepted-slot rejection falsifies this implementation.

## Exact one-shot command

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_experiment_seed_guard.py
```

Maximum 60 seconds. Recompute all listed hashes from repository root with stop-on-error before this single run. Any mismatch or test failure stops M872; preserve the result and do not repair/replay under this freeze. Passing validates only the isolated guard primitive and does not certify any existing runner until that runner is separately integrated and frozen.

## SHA-256 frozen inputs

```text
30876e501eba6424f586281178c1eda5fea4bf3c170f53936c7b45f1400b4ad5  ai-vault-scrabble/AI_Vault/experiments/M-872_three_family_slate.md
352c719863879f26500fb7fe2561a0f697cbcbb4990a1b5690ed6c36ee5a1713  ai-vault-scrabble/AI_Vault/experiments/M-872_seed_guard_preregistration.md
d8e13cbe91f113fa01d7ab0b424dd49ba41aabc9721a971a98d1d038ac4b0e5f  mitsake/scrabble_engine/experiment_seed_guard.py
014523cde0db5a9443ec902787bff385390ee8e6ccf8921f0e90fb044ff4a667  mitsake/tests/test_experiment_seed_guard.py
41c6379f3d16585bc0181850ed36b9b39c160251e55464debffe360973da23c9  mitsake/pyproject.toml
```
