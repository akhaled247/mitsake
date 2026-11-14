# M485 results — Macondo v0.13.9 `macondo-tf` frontier screen

**Disposition:** complete, integrity passed, not crushed, and inconclusive. The directional loss hypothesis was contradicted by the screen estimate. No general strength, promotion, or champion claim follows.

## Reproducibility and integrity

- Five fresh NWL23 games, seeds `20268188-20268192`, completed in 108.9 seconds; no games truncated.
- Macondo tag v0.13.9, commit `8a2a24b`; `FAST_ML_BOT`, model `macondo-tf`, CPU ONNX Runtime 1.29.1. The isolated seeded CGP helper loaded the model and returned the same legal opening move on three repeated requests. The actual opening move also parsed and applied legally through Mitsake's NWL23 rules.
- The frozen reference was EX-182: Rust, 12 candidates, eight requested depth-2 trials, 1,200 ms cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, and exact endgame threshold 6.
- Every game completed through legal parsed moves. The public turn stream has 121 decision events (61 Mitsake, 60 Macondo), no captured private search rack, and no truncation.
- Frozen inputs and pre-run SHA-256 values: `M-485_implementation_freeze.json`. Panel and turn artifacts: `M-485_results.json`, `M-485_turns.jsonl`.

## Primary result

- Mitsake wins: **3/5**; losses: **2/5**; score rate **0.60**.
- Mean Mitsake spread: **+110.6** points/game; standard error **67.86**; recomputed descriptive t95 interval (df=4) **[-77.82, +299.02]**.
- Game spreads in seed order: **+90, -5, +365, -6, +109**.
- All five games ended by normal playout. The mean is highly influenced by the +365 result; the other four games averaged +47.0. The five-game interval spans zero and is not evidence of a reliable advantage.

The preregistered directional prediction was a Mitsake loss. This screen did not support it: Mitsake's mean was positive and the two losses were close. It also does not establish a Mitsake win over Macondo's frontier bot because the sample is small and uncertain. The raw panel's `spread_ci95` field uses a normal approximation (1.96×SE), not a t critical value; the interval above is recomputed from the archived game results as required by the preregistration. The raw JSON remains unchanged.

## Compute observations

From `decision_elapsed_ms` in the turn events, including helper process startup and model loading:

| Agent | Decisions | Median ms | p90 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: |
| Mitsake EX-182 | 61 | 876.1 | 1,366.6 | 2,105.2 |
| Macondo `FAST_ML_BOT` | 60 | 976.1 | 1,009.5 | 1,076.9 |

These are end-to-end CPU decision times, not neural-network kernel time. Macondo's process is restarted per CGP request in this harness, so the measured result includes model startup overhead. EX-182 hit its depth-2 cap on 25/61 Mitsake decisions (40.98%). This is a roughly comparable decision-time scale on this machine; it is not a benchmark claim about intrinsic model latency or hardware-independent cost.

## Decision and next experiment

The registered non-crushing screen condition passed, so M486 is preregistered on twenty new seeds `20268193-20268212` to estimate this same matchup with the same frozen EX-182 court and Macondo setup. M486 uses a 14,400-second cap and classifies a frontier win only at mean spread >=+8 with a 95% interval lower endpoint >0, matching the project's existing significant-win convention. No M485 seed will be reused.

This frontier track leaves the official v0.13.8 ladder, EX-182 court definition, promotion process, and champion defaults unchanged.
