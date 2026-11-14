# M-420 results: M-417 exact-endgame deadline diagnostic

**Disposition: exact endgame is the measured source of the M417 decision overruns. The nominal 6,000 ms deadline does not bound it. No strength inference.**

The final frozen runner replayed the three audited train/validation outliers three times each, explicitly in Rust mode, and recorded the exact-solver counters. All nine calls completed one exact solve and returned a legal move. Exact solver medians were 9.282, 10.527, and 14.117 seconds, closely matching full decision medians of 9,363.4, 10,627.9, and 14,120.6 ms. Native depth-2 was not called (0 ms); later Python root move generation took 87.3, 105.1, and 3.6 ms. Each state had bag count zero and opponent rack size 2, 2, and 5, within the configured exact threshold of six.

| State | Collected ms | Replay median full wall ms | Median exact solve s | Median post-exact root movegen ms | Bag + opponent rack |
|---|---:|---:|---:|---:|---:|
| train seed 20267171, turn 10 | 9,503.6 | 9,363.4 | 9.282 | 87.3 | 2
| train seed 20267202, turn 13 | 10,850.5 | 10,627.9 | 10.527 | 105.1 | 2
| validation seed 20267238, turn 12 | 14,698.9 | 14,120.6 | 14.117 | 3.6 | 5

The causal mechanism is directly observed: `SearchAgent` enters exact solving before depth-2 search, and exact solve time accounts for nearly all wall time. Since the depth-2 branch is never entered, its zero trial count and false cap-hit flag are expected; the cap does not currently govern exact solving. The cooperative movegen setting only applies to native move generation. No claim is made that exact answers are incorrect.

The first two harness attempts were excluded before valid results (one inherited non-Rust mode; one failed closed on an unavailable explicit timer). A preliminary replay was not used because its fallback timer was mislabeled. The final preregistered amendment records `exact_seconds` / `exact_solves` directly and separates post-exact Python root generation from native timing. Only training and validation traces were opened; M417 test remains retired and was not accessed.

## Next experiment

M421 should prototype deadline-aware exact solving with a legal fallback under the frozen six-second overall budget. Measure exact nodes/time, overshoot, fallback legality, and exact parity on completed solves. Keep it compute-only until correctness and feasibility pass; no production default or champion change.

## Reproduction

`mitsake/.venv/Scripts/python.exe mitsake/scripts/m420_root_generation_cap_diagnostic.py`
