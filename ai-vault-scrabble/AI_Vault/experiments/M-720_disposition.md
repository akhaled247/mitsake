# M720 disposition: equity-anchored behavior-cell action support

**Date:** 2026-11-17. **Primary family:** Root candidate generation and action support (family streak 1). **Outcome:** integrity passed; preregistered advancement and evidence-against gates both missed, so inconclusive. No strength inference.

## Feasibility and integrity

- Synthetic support tests: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_m720_behavior_cell_support.py -q` — **7 passed**. They cover descriptor boundaries, 4 equity anchors, eight distinct-cell elites, sparse-map fallback, canonical uniqueness, and invalid inputs.
- Fixed seed-free fixture pool 7200001-7200100 found first eligible root at seed **7200004**, turn 14, after four games. Python/native full legal-action order parity passed. The union had 12 actions and used 1,536 calls; root runtime was **22.10s**, fixture discovery **11.30s**, peak worker RSS **11.3MiB**. Fixture treatment/control overlap was 12/12; values were discarded as registered.
- Implementation/native freeze: `d68f5bef66b03d5c48283714afa51bab0333da3f24fb663d2916ac2c41843cf1`; loaded native SHA `119d3f0f873db3d3ca53d4ddbc492d63c293a4cc6040dc3835630d34a4966e20`.
- Reserved source frame 7200201-7200500. One-shot cohort: 20 roots from 87 completed games through seed 7200287; cohort SHA `937ae5e2ea0aca67437adc5676226435d5d03fd99355682876986e4e4109a2f6`. Retire used 7200201-7200287 and unused 7200288-7200500.
- All 20 roots completed 128 common worlds per union action; 31,104 native calls total. Result SHA `3665ae1cdff766160d434e8b3483d04ab0674c5367f87acf02f0bfde537ac4ed`; root runtime maximum 34.65s. Freeze/cohort/row linkage, world separation, finite values, call counts, board immutability, and regret recomputation all passed.

## Primary result

Treatment-minus-equity-top12 regret was **0.000 points/root**, root-bootstrap 95% CI **[0.000, 0.000]**. Both treatment and control selected the best action in the registered union reference on all 20 roots. Treatment support differed from control on 14 roots, mean overlap was 11.85/12, and the cell stage contributed a mean 1.15 new-cell actions/root. The observed result is exact equality on this cohort; under the preregistered rules it is **INCONCLUSIVE**, since the advancement threshold was missed and the evidence-against criterion (CI lower endpoint >0) was also missed.

This supports a diagnostic observation: the fixed 4+8 descriptor support sometimes changed membership but did not improve the measured fixed-depth-2 decision on these Random-vs-Greedy roots. It does not establish that quality-diversity support is generally useless or harmful. The reference is only the union of the two 12-action supports, not the full legal set or terminal utility.

No data from M669/M714-heldout/M716-M719 were used for tuning. No Macondo seeds, strength evidence, production/default/champion/EX-182 changes, or ladder promotion.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m720_behavior_cell_support.py -q
.\.venv\Scripts\python.exe scripts/m720_tier1.py
.\.venv\Scripts\python.exe scripts/m720_runtime_probe.py
.\.venv\Scripts\python.exe scripts/m720_freeze.py
.\.venv\Scripts\python.exe scripts/m720_reserve_seeds.py
.\.venv\Scripts\python.exe scripts/m720_collect_states.py
.\.venv\Scripts\python.exe scripts/m720_run.py
.\.venv\Scripts\python.exe scripts/m720_analyze.py
```

Collection, run, and analysis are one-shot writers; do not rerun them against the consumed seed frame.
