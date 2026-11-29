# M872 results and disposition

**Result: PASS — isolated reservation-bound guard mechanism.** All five source hashes matched before and after the single focused run. Python 3.13.14; 8/8 tests passed in 0.23 seconds. The adversarial stale schedule matching M871's old/new reservation mismatch was rejected at construction; invalid stage/seed and duplicate slot cases were rejected without another factory invocation. The guard consumes a slot before calling the factory, so a factory exception cannot authorize replay. No registered Scrabble game seed or position was used.

This establishes only the helper's tested behavior. Existing experiment runners remain uncertified until they load their own frozen manifest, provide their intended schedule, and use the guarded factory at every game-construction path. In particular, do not relabel M871's quarantined files or use its outcomes. Next substantive research must remain outside Root because the streak is two; M872 is infrastructure-only and does not reset/advance that streak. Champion `champion-guarded-legacy-depth1`, production defaults, and M794 baseline are unchanged.

Reproduce from `mitsake/` with `SCRABBLE_ENGINE=python`, `SCRABBLE_NATIVE=0`:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_experiment_seed_guard.py
```

See `M-872_seed_guard_source_freeze_v01.md` for exact frozen hashes and command.
