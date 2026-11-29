# M776 disposition: direct-telemetry M752 confirmation

**Status: integrity pass; strength gate failed; efficiency gates passed; no promotion.**

## Frozen question and method

M776 compared the unchanged, opt-in M752 16-worker Mitsake package with pinned Macondo v0.13.9 SIMMING on 32 fresh seed clusters and 64 NWL23 games. Each cluster was a seat-swapped pair with agent racks preserved. The preregistered primary strength gate required mean spread at least +10 points/game and a two-sided 95% Student-t lower endpoint above zero. The raw efficiency gate required the one-sided 95% upper endpoint of the mean cluster log decision-wall ratio below zero. Amendment 01 additionally required that efficiency gate to pass after subtracting a conservative upper bound on Macondo wrapper/telemetry time.

All 32 reserved clusters (20297304-20297335) completed once. The collection driver reported 32/32 integrity passes. Before opening outcomes, every source hash in `M-776_source_freeze.json` was rechecked: 163/163 matched. The frozen aggregator was run once after collection and wrote `M-776_aggregate.json`.

## Results

- Mean Mitsake-minus-Macondo spread: **-23.80 points/game**, 95% t CI **[-49.59, +1.99]**, n=32 clusters. The +10 mean threshold and positive-lower-bound requirement both fail.
- Wins/draws/losses over 64 games: **23/0/41** for Mitsake.
- Raw Mitsake/Macondo decision-wall geometric ratio: **0.03433**; one-sided 95% upper ratio **0.04013**. Raw efficiency gate passes.
- Conservative adjusted geometric ratio: **0.03435**; one-sided 95% log upper endpoint **-3.2151** (ratio about **0.0402**). Adjusted efficiency gate passes.
- Secondary geometric process-CPU ratio: **0.01223**. Mean process CPU per cluster was about **40.64s Mitsake** and **3575.62s Macondo**.
- Joint claim: **FAIL**. The direct comparison does not demonstrate stronger play and does not meet the strength threshold.

The time and CPU ratios show that the fixed worker count did not make this a compute-matched comparison: Mitsake consumed far less work than SIMMING. The negative spread therefore establishes that the M752 package, at its measured budget, is weaker against this pinned opponent; it does not establish that Mitsake is weaker at equal compute. The broad strength interval is also inconclusive about the underlying mean's sign. No champion, default, or promotion-court state changed.

## Interpretation and falsification

The strongest evidence-supported limitation exposed here is **underinvestment in move evaluation per decision relative to SIMMING**, compounded by unknown decision quality. Mitsake used roughly 1.2% of Macondo's measured process CPU and 3.4% of its decision wall, while losing 41 of 64 games. This supports testing a compute-matched budget frontier before attributing the gap to a specific evaluator or belief-state defect. It does not justify a production increase in search limits: extra computation may fail to improve move quality, and matching the opponent's wall time alone would not match its CPU work.

The seat-swapped per-game descriptive means were -11.59 and -36.00 points; their paired difference was 24.41 with a 95% interval [-26.16, +74.97]. This is an exploratory anomaly only, not evidence of a starting-player interaction. Do not tune to it without a newly preregistered, held-out test.

## Reproduction

From `C:\GitHub\scrabble\mitsake`:

```powershell
.\.venv\Scripts\python.exe scripts\m776_aggregate.py
```

The collection was run with:

```powershell
.\.venv\Scripts\python.exe scripts\m776_run_all.py --execute
```

The aggregator is a one-shot frozen analysis and has already been run. Do not rerun it against changed artifacts or inspect M770 outcomes. M776 source and data artifacts are in `AI_Vault/experiments/M-776_*` and `AI_Vault/experiments/M-776_data/`.

## Next experiment

Register M777 as a compute-matched diagnostic frontier against the same pinned Macondo version, with fresh seeds and development/confirmation separation. Compare the frozen M752 baseline with at least one substantively higher-budget Mitsake policy under an explicit per-game process-CPU budget; measure spread, decision wall, CPU, and move-generation/search costs. Include a mechanism check that verifies the added budget is actually spent and changes the selected move distribution. Preregister stop rules and uncertainty before invoking seeds. If higher budget fails to improve strength or move quality, shift to a structural hypothesis (belief-state/opponent-rack modeling or candidate-selection quality) rather than continuing blind scaling. No results from M776 may serve as M777 confirmation data.
