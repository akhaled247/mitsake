# M459 results: displacement-bounded two-ply ordering

## Data and correctness

This was a development follow-up on the same 36 M458 training positions across 18 game groups, as preregistered. It is not independent confirmation. Baseline, full two-ply, unbounded K=32, and displacement-bounded K=32 modes were evaluated in alternating order. All selected moves were legal and exact utilities matched baseline on every row.

## Results

| Mode | Wall ratio | Node ratio | Groups faster | Worst group ratio | Gate |
|---|---:|---:|---:|---:|---|
| Full two-ply | 1.037 | 0.576 | 6/18 | 3.161 | Fail |
| Unbounded K=32 | 0.782 | 0.578 | 13/18 | 2.661 | Fail |
| Max displacement 2 | 1.032 | 1.037 | 4/18 | 1.186 | Fail |
| Max displacement 4 | 1.083 | 1.068 | 3/18 | 1.304 | Fail |

The displacement bounds controlled worst-group slowdown but also removed useful node savings. Neither bounded mode passed the development runtime/group gate. In particular, the candidate that reduced the tail most did not produce a general speedup.

## Decision

Reject fixed displacement limits as a practical ordering improvement. Retain the result as evidence that aggressive two-ply ordering trades large average node gains for unstable tails, while conservative rank movement preserves cost but loses the gain. Do not tune displacement thresholds on this reused development set. No held-out claim, production default, or champion change.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m459_displacement_bounded_analysis.py --preflight`, then run the frozen analyzer.

**Metadata note:** the analyzer's JSON currently labels its split `fresh-training-development`; the preregistration and actual inputs correctly identify these as reused M458 development positions. Treat this report and the M459 preregistration as authoritative about data provenance; the JSON label is a reporting defect, not a data-integrity defect.
