# M654 preregistration amendment: local build entry point

Before build/test execution, correct the reproduction command. This environment has maturin 1.15.0 available through `python -m maturin`; there is no `.venv/Scripts/maturin.exe`. The scientific procedure, source freeze, fixtures, and acceptance gates are unchanged.

Use:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
```

This amendment was recorded before build/test execution.
