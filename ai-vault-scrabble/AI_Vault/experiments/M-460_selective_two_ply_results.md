# M460 results: selective two-ply trigger

## Data and correctness

M460 reused all 36 audited M458 development positions across 18 games. This is an in-sample mechanism diagnostic. Baseline, ungated K=8, and gated K=8 all returned legal moves and exact utilities matched baseline on every row.

## Results

| Mode | Wall ratio | Node ratio | Groups faster | Worst group ratio | Gate |
|---|---:|---:|---:|---:|---|
| Ungated K=8 | 0.918 | 0.761 | 14/18 | 3.120 | Fail |
| Gated K=8 | 0.925 | 0.761 | 12/18 | 3.163 | Fail |

The gate required the best two-ply estimate among the top eight immediate-score actions to strictly improve on the baseline-first action's two-ply estimate before reordering. It did not reduce node counts relative to ungated K=8 and slightly worsened aggregate runtime and group coverage. The shallow comparison did not reject the harmful reordering cases on these positions.

## Decision

Reject this baseline-first value trigger as a general safeguard. Do not tune its threshold on M458 positions. Static prefix ordering remains unsuitable for promotion: M458 missed the tail gate, M459 removed gains with rank bounds, and M460's shallow trigger did not control the tail. Keep production root order mode 0 unchanged. Next investigate a recombination that searches the baseline-first move first to establish its alpha/beta bound, then applies two-ply ordering only to remaining moves; evaluate on development data before any fresh confirmation.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m460_selective_two_ply_analysis.py --preflight`, then run the frozen analyzer.
