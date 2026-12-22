# M1329 closeout — constrained score-guard selector activation

## Integrity and activation

All 40 preregistered fresh roots completed the native 6×4 search with 24/24 independent trials and a six-root estimate vector. Python and Rust constrained-selector helpers agreed on every root, and recorded estimates reconstructed the exact native selected index on all roots.

Static rank one was the only score-feasible candidate on 24/40 roots (60%). The raw rollout winner was vetoed on 16/40; nine roots had a nonstatic feasible estimate winner. However, the proposed constrained selector would change the current control action on only **2/40** roots. The frozen activation gate required at least 4/40, so it failed. Mean native search time for complete roots was 90.44ms; the 40-root screen took 6.36s. No terminal worlds or outcomes were used.

## Validation

The Rust release extension built successfully. Focused guard, Rust/Python search parity, common-rack API, and agent tests passed. Both full unit-suite commands stopped during collection on the same 16 pre-existing missing SciPy/psutil imports recorded on the frozen baseline in M1322; no changed-surface failures appeared. The route's targeted tests passed, so the baseline-failure exception applies.

## Decision

**CLOSED / NO USEFUL ACTIVATION FOR THE CONSTRAINED SELECTOR.** Do not integrate it into production and do not run terminal value games for this selector. Retain the native estimate/selected-index telemetry as a diagnostic API for reproducible root analysis. The high sole-feasible prevalence motivates idea 3 from `LUNA_ENGINE_IDEAS_05.md`: prove and measure a no-rollout fast path only where static rank one is the sole score-feasible root, preserving the exact independent sampling/RNG contract and all dispatch semantics.
