# M1258: 6x64 vs 6x4 under equal Macondo clocks

Both arms passed independent outcome-excluding audits: 80 terminal games / 40 fresh seat-swapped clusters each, with 1,962 control and 1,978 candidate completed actor decisions legally replayed and clock-reconciled. The arms shared seeds 20302747-20302786, preserved initial deals, and used pinned Macondo Zig v1.0.8 `go auto` / `macondo-tf`, NWL23, four workers, and 2,000 ms per decision.

- Control 6x4 W-D-L 38-0-42; MP 0.4750 (cluster bootstrap 95% CI [0.3750,0.5750]).
- Candidate 6x64 W-D-L 38-0-42; MP 0.4750 (95% CI [0.3625,0.5875]).
- Paired candidate-minus-control MP delta 0.0000; 95% CI [-0.1375,+0.1250]. Registered positive gate failed. Candidate had positive MP difference in 11 clusters, control in 10, and 19 ties, with net zero.
- Mean spread: control -4.86, candidate -8.26; paired delta -3.40, 95% CI [-28.98,+21.78].
- Mean game-total thinking: control SearchAgent 962 ms, candidate 11,621 ms, Macondo 17,729 ms. Candidate/control SearchAgent time ratios to Macondo were 0.655/0.054.

**NO ADVANCE.** Uniformly increasing the native root budget from 4 to 64 trials did not improve wins or spread in this 40-cluster comparison and used about 12x more SearchAgent game time. Keep the 6x4 champion defaults. This is not evidence that adaptive common-rack allocation or a better evaluator cannot help; any new mechanism needs a separately defined and tested hypothesis.

Artifacts: `M1258_summary.json`, both arm audit JSONs, preregistration, and source/dependency freezes. Seed block 20302747-20302786 is CONSUMED.
