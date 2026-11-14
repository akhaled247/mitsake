# M515 result: fixed-four-world independent replication

**Disposition: invalid for paired strength inference; unchanged K4 is closed.** The 40 games completed and the frozen files match, but Mitsake exceeded the registered 1,200 ms decision limit four times. The observed paired result is retained as descriptive data only. The preregistered confirmation criterion also failed.

## Integrity and deviations

- All 20 registered seeds (20269613-20269632) completed one game in each arm: 40/40 terminal games, no truncations, legal completion, same seat assignment within each pair, and no helper failures. The combined runtime was 1,866.7 seconds, within the 14,400-second wall cap.
- All 40 frozen implementation/data hashes matched the pre-evaluation freeze. Macondo v0.13.9 `SIMMING_BOT`, explicit NWL23, one thread, and 3,000 ms context were used in both arms.
- The frozen Mitsake decision limit was 1,200 ms. The control arm recorded three overruns (maximum 1,432 ms); treatment recorded one (maximum 1,274 ms). These violate the registered compute condition and invalidate paired strength inference. The fixed-size paired values below must not be read as a valid compute-matched estimate.

## Recorded paired values (descriptive only)

- Treatment-minus-control spread differences: `[44, 68, -22, -77, 33, -51, -1, -6, -77, 53, -37, 46, -56, -359, -52, -187, 53, 4, -375, -29]`.
- Descriptive paired mean: **-51.4 points**; nominal paired t 95% interval (df=19): **-109.2 to +6.4**; signs 7 positive / 13 negative / 0 ties.
- Control: mean spread **+41.35**, 11-0-9 W-D-L. Treatment: **-10.05**, 8-0-12. Arm intervals are descriptive and do not repair the budget violation.
- Full depth-2 trials: 23,751 control vs 8,344 treatment; cap hits 138 vs 229. Median Mitsake decision time was 928.5 ms vs 929.7 ms. Similar medians conceal the recorded deadline overruns.

## Interpretation and next direction

M515 does not confirm fixed-four-world response evaluation. Since the observed paired mean is not positive and its nominal lower endpoint is below zero, the preregistered stop rule for repeating unchanged K4 applies; no further replication of this package is authorized by its preregistration. The budget violations independently prevent a strength claim. No pooling with M513/M514, no promotion inference, and no production default or champion change.

Redirect to selective allocation: first evaluate inexpensive score-only root trajectories, then spend information-set response-search work only on decisions where candidate values remain close or the public board exposes high opponent-response volatility. The next experiment should isolate whether selective allocation preserves response quality while restoring full-search throughput under a hard measured decision budget. Register fresh public states and a new implementation before evaluation; do not tune on M515 game seeds.

## Artifacts and reproduction

- Preregistration/freeze: `M-515_four_world_response_independent_replication_preregistration.md`, `M-515_implementation_freeze.json`.
- Panels and traces: `M-515_control.json[l]`, `M-515_treatment.json[l]`, logs, and `M-515_supervisor.json`.
- Paired calculations: `M-515_paired_analysis.json` (mechanical calculation); validity disposition: `M-515_integrity_audit.json`.
- Reproduce the calculation from `mitsake/` with `.venv/Scripts/python.exe scripts/m515_analyze.py`.

Champion, defaults, and official EX-182 court remain unchanged.
