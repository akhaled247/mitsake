# M458 results: bounded-prefix two-ply root ordering

## Cohort and integrity

Twenty fresh mobility-policy training games (seeds 20267645-20267684) completed in four batches (392.016 seconds total). The public audit passed: 932 public decision rows, 36 eligible high-branch exact positions across 18 game groups. No actions, outcomes, or hidden racks were collected.

## Exact development comparison

All five modes returned a legal move with baseline-identical exact utility on all 36 positions. Runtime/node geometric means are treatment divided by baseline.

| Mode | Wall ratio | Node ratio | Groups faster | Worst group ratio | Gate |
|---|---:|---:|---:|---:|---|
| Full two-ply | 1.033 | 0.576 | 4/18 | 3.049 | Fail |
| Bounded K=8 | 0.894 | 0.761 | 14/18 | 2.865 | Fail |
| Bounded K=16 | 0.843 | 0.658 | 10/18 | 2.287 | Fail |
| Bounded K=32 | 0.812 | 0.578 | 10/18 | 2.303 | Fail |

Every candidate missed the preregistered worst-group ceiling of 2.0. K=8 had the strongest group count but only marginal aggregate wall gain; K=16/32 reduced average wall time more but had lower group consistency and remained above the tail ceiling. Position-level regressions were large: K=8 reached 8.87x on seed 20267666 turn 41; K=16/32 reached about 5.3x on seed 20267677 turn 43. These data do not support a fresh confirmation or production change.

## Interpretation

Two-ply prefix ordering has a real development node-reduction signal, but its ordering can cause severe position-specific alpha-beta regressions. The frozen overall runtime/tail criterion failed. Preserve all modes as opt-in research only; mode 0 and champion/default remain unchanged.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m458_generator_supervisor.py --preflight`, followed by the frozen supervisor, public audit, and `m458_bounded_two_ply_analysis.py`.
