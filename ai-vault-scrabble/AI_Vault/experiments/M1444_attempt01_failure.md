# M1444 attempt 01: local opponent asset failure

The M1444 identical-policy smoke exited before producing a result. The local Macondo v0.13.8 executable panicked in `shell.NewShellController` while opening `data/strategy/default/winpct.csv`; that file is absent from `.tools/macondo-v0.13.8/data`. No game move or outcome was produced. The Python traceback and Macondo stderr were captured in the M1444 attempt 01 tool output; no formal game seed was invoked or consumed.

Preflight found the already-local `.tools/macondo-v1.0.8/unpacked/data/strategy/default/winpct.csv` (507,600 bytes) and matching `macondo.exe`. Amendment 02 points the smoke to this complete bundle. This is environment repair only; the seed and smoke checks are unchanged.
