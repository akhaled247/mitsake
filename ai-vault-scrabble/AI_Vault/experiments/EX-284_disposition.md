---
title: EX-284 disposition
agent_load: default
---

# EX-284 disposition — no supported local reference gain

Status: **complete local reference screen; advancement criterion failed**. This is not a general-strength or per-game efficiency result, and no champion/default changed.

## Results

Preflight passed with zero labels, searches, or Macondo calls. The fresh cohort produced 24 legal positions across 12 source-game clusters, with 12 early and 12 late states. No positions from EX-283 were reused.

Both resource gates passed:

- Expected root trials: control 6,576; treatment 6,512; treatment/control **0.9903** (gate 0.95-1.05).
- Mitsake process CPU: control 220.58 s; treatment 226.66 s; ratio **1.0276** (gate 0.95-1.05).
- Decision wall totals: control 232.80 s; treatment 239.16 s (treatment/control 1.0273).

Action agreement did not improve. Control matched Macondo on **12/24 (50.0%)**; treatment matched on **11/24 (45.8%)**, paired difference **-1/24 (-4.17 percentage points)**. The game-cluster bootstrap 95% interval was **[-16.67, +8.33] percentage points**. Early agreement was 8/12 control versus 6/12 treatment; late was 4/12 versus 5/12. The reference move was present in 20/24 control supports and 22/24 treatment supports, so the wider pool improved reference-action coverage but did not improve the chosen move.

Both arms ran 4,608 nominal root-trial slots; actual candidate-root work was nearly matched as above. Each arm hit the depth-2 cap on 19/24 decisions and recorded roughly 2.5k depth-1 fallback trials. This substantial fallback behavior limits interpretation to the registered capped local policy-reference screen. It does not establish which arm is stronger in full games.

## Conclusion

The registered claim that width 24 with 8 trials would increase local Macondo action agreement at matched root work/CPU is **not supported** on this cohort. The greater support included two additional reference moves, but the treatment selected one fewer reference action overall and had a broad interval crossing zero. Do not advance this package, tune it on these states, or change production settings. Macondo agreement is only a policy-reference proxy.

EX-283's preceding feasibility stop established why the 16/9 schedule was not matched; its 24 local seed labels are retired and had no action outcomes. EX-284 used fresh labels **2840101-2840112**, now fully retired. No official Macondo match seed, cloud transfer, full game, or promotion court was used.

## Reproduction and continuation

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/ex284_equal_work_root_support.py --preflight
& '.venv/Scripts/python.exe' scripts/ex284_equal_work_root_support.py --execute
```

Raw rows, telemetry, bootstrap, root counts, source hashes and manifest are under `EX-284_data/`. The root-support breadth-versus-uniform-sampling package is closed at this diagnostic tier. Re-rank the remaining established integrations against the current gap matrix; preserve M796's full-match host restriction and M815's NWL23 rights boundary. No competitive claim or champion adoption is warranted.
