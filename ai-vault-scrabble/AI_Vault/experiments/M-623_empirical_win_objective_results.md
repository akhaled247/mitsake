# M623 result: empirical W/D/L objective versus spread

**Date:** 2026-11-14. **Primary family:** Evaluation / utility (streak 1). **Disposition:** integrity passed; relative gate inconclusive. No default, champion, or strength-promotion change.

## Frozen run and integrity

M623 used fresh paired seeds 20270553–20270572 against pinned Macondo v0.13.9 SIMMING_BOT under the unchanged EX-182 settings. A used the current spread objective; B changed only `depth2_objective` to the existing `empirical_win_prob`. The runner captured each arm's stdout/stderr to its log and emitted no outcomes until both arms had finished. The 21-file implementation/runtime freeze matched, and the analyzer verified panel, turn-stream, and log hashes, exact seed pairing, 20 terminal games per arm, court parity, and zero integrity failures before calculating the primary endpoint.

Combined collection took 2,218.995 seconds. A took 1,107.633 seconds; B took 1,100.997 seconds. No seeds were replaced or pooled with M616. The M616 data remain exploratory and were not included in this analysis.

## Results

| Arm | W-D-L | Mean spread | 95% panel interval | Full trials | 1.2s cap hits | Panel time |
|---|---:|---:|---:|---:|---:|---:|
| A: spread | 9-0-11 | +2.25 | [-49.28, +53.78] | 27,916 | 104 | 1,107.63s |
| B: empirical W/D/L | 12-1-7 | +39.70 | [-13.77, +93.17] | 29,365 | 104 | 1,101.00s |

The preregistered paired spread difference B-A was **+37.45 points**, with two-sided paired t 95% CI **[-12.61, +87.51]** (df=19). The frozen advancement rule required mean >=+8 and lower endpoint >0; it was **not met**. The upper endpoint is not below zero, so this is not evidence against the objective either. The interval includes no relative effect and substantial positive benefit.

The 12-1-7 versus 9-0-11 W/D/L, absolute spreads, and rollout counts are secondary descriptive outcomes. They cannot substitute for the paired interval. Both absolute panel intervals include zero. This 20-pair result does not establish improvement, official rung strength, or general superiority across opponents.

## Interpretation and next work

The clean replication resolves M616's blinding/protocol defect but leaves the registered utility hypothesis statistically inconclusive. The positive point estimate and descriptive W/D/L difference justify retaining the objective as an opt-in research treatment; they do not justify another outcome-triggered look on these seeds or production adoption. Do not tune the scoring rule on this cohort. Any future confirmation must be separately preregistered on fresh data and account for the prior looks without changing repository promotion gates.

No champion/default, official benchmark, or ladder state changes. The primary-family streak is 1 in Evaluation/utility; choose the next substantive experiment using a documented multi-family slate.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m623_freeze_inputs.py
.\.venv\Scripts\python.exe scripts\m623_collect_objective_panel.py
.\.venv\Scripts\python.exe scripts\m623_analyze_objective_panel.py
```

The collection runner refuses to overwrite artifacts and keeps arm output in logs until both arms complete. Freeze, manifest, paired result, panels, turn streams, logs, and analyzer are archived under `AI_Vault/experiments/` and `bench-external/`.
