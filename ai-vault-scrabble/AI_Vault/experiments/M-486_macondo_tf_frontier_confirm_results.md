# M486 results — fresh-seed EX-182 vs Macondo `macondo-tf`

**Disposition: inconclusive frontier characterization.** M485's positive five-game screen did not replicate as a clear advantage. The 20-game estimate leaned negative but its interval includes zero. This neither establishes a general Mitsake loss nor clears any official rung.

## Integrity

- Twenty fresh games on `20268193-20268212`, all ended by normal playout; zero truncations, seed mismatches, model-load failures, or legality failures.
- Same EX-182 Mitsake court and Macondo v0.13.9 `FAST_ML_BOT` / `macondo-tf` / CPU ONNX Runtime 1.29.1 configuration as M485.
- All 23 frozen inputs matched their pre-run SHA-256 and size records before launch. Freeze: `M-486_implementation_freeze.json`.
- Raw panel: `M-486_results.json` (SHA-256 `3dc9942551e7a4c2a30c839dbc4ac700ca5f122f2c774feb6ccbe3628b6458f5`). Turn telemetry: `M-486_turns.jsonl` (SHA-256 `d629db71ea1a2001085d004d3284bb983d3ba5d518be67980c08bac8c16ae6a1`).

## Primary outcome

- Mitsake wins **8/20**, loses **12/20**, draws **0**; score rate **0.40**.
- Mean spread: **−19.95** points/game; standard error **20.83**.
- Preregistered two-sided 95% t interval (df=19): **[−63.55, +23.65]**.
- The preregistered frontier advantage condition (+8 mean and lower endpoint >0) failed. The disadvantage condition (−8 mean and upper endpoint <0) also failed. Classify as inconclusive.
- Seat-start descriptive means: **+14.9** over ten Mitsake-start games and **−54.8** over ten Macondo-start games. This imbalance reinforces caution; there are only ten games per seat and seed draws are not a seat-paired match.

The five-game M485 screen was +110.6, heavily influenced by one +365 game. On M486's fresh seeds, Mitsake's mean was negative and uncertain. Taken together, these data do not support M485's directional implication that EX-182 reliably dominates `macondo-tf`; neither do they demonstrate a statistically supported loss.

## Reporting correction

The generic panel JSON field `spread_ci95` is a normal-approximation interval (1.96×SE), while M486's preregistration specifies a t interval. The classification above uses the preregistered t interval recomputed from the archived game-level mean and standard error. The JSON interval `[-60.77,+20.87]` remains preserved unchanged. M485's results report had the same interval-label mistake: its corrected five-game t interval is **[−77.82,+299.02]**, not `[-22.41,+243.61]`. This reporting correction does not change either mean or decision classification; both intervals include zero.

## Compute and execution

The panel completed in **429.9 seconds**. The public turn log contains **480** decisions: 241 Mitsake and 239 Macondo.

| Agent | Median decision ms | p90 ms | Maximum ms |
| --- | ---: | ---: | ---: |
| Mitsake EX-182 | 869.5 | 1,278.5 | 1,926.0 |
| Macondo `FAST_ML_BOT` | 974.1 | 1,000.0 | 1,149.4 |

End-to-end time includes Macondo helper process and model loading. Mitsake hit its depth-2 cap on 62/241 decisions (25.73%). These figures describe this Windows CPU harness, not hardware-independent algorithm costs.

## Next experiment

The next high-information step compares Macondo's two shipped transformer policies on matched fresh starts. The author reports `macondo-tf-selfplay` beats the default model head-to-head while scoring slightly lower against HastyBot. M487 will test whether that opponent-specific reversal changes Mitsake's result, using paired tile seeds and identical EX-182 behavior. This is a source-derived hypothesis test, not an assumption that the upstream result transfers.

The official Macondo v0.13.8 ladder, EX-182 court definition, promotion process, and champion defaults remain unchanged.
