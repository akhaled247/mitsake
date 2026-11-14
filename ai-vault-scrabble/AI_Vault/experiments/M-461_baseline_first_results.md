# M461 results: preserve the baseline-first action

## Data and correctness

M461 reused all 36 audited M458 development positions across 18 games. Baseline and both candidates returned legal moves with exact utility matching baseline on every row. This is mechanism diagnosis, not confirmation.

## Results

| Mode | Wall ratio | Node ratio | Groups faster | Worst group ratio | Gate |
|---|---:|---:|---:|---:|---|
| Keep baseline first, K=8 | 0.986 | 1.001 | 13/18 | 2.833 | Fail |
| Keep baseline first, K=32 | 0.915 | 0.819 | 12/18 | 2.320 | Fail |

Keeping the first action changed no universal property: K=32 retained a useful node reduction but its average runtime remained above the 0.90 gate and its worst group remained above 2.0. K=8 gave negligible mean node/runtime change and retained a large tail.

## Decision

Reject the baseline-first ordering recombination for promotion. Do not tune K on reused M458 positions. Next test a different search procedure: root-level principal-variation search (null-window probes for later actions, with full-window re-search when a probe improves the incumbent). Keep exact utility and legality parity as hard gates; mode 0 remains default.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m461_baseline_first_analysis.py --preflight`, then run the frozen analyzer.
