# M500 results: EX-182 vs Macondo default transformer

## Disposition

**INCONCLUSIVE; no strength or promotion claim.** The preregistered Macondo-advantage rule required mean Mitsake spread <= -8 and a 95% interval entirely below zero. The observed mean was -7.73, and the interval includes zero.

## Frozen run and integrity

- Macondo v0.13.9 commit `8a2a24b`, NWL23 `FAST_ML_BOT`, model `macondo-tf`, CPU ONNX Runtime 1.29.1.
- Mitsake EX-182 settings as specified in the preregistration; 1.2s nominal rollout cap, one thread.
- Fresh seeds 20268578-20268777, 200/200 games, alternating first seat 100/100, no retries or replacements.
- Result JSON reports zero truncated games and 4,866 telemetry rows; the result seed range matches the reservation. Total experiment wall time was 4,659.2s.
- Implementation freeze remains at `M-500_implementation_freeze.json`; the result JSON records the run configuration and opponent version.

## Primary result

| Metric | Result |
|---|---:|
| Mitsake wins / draws / losses | 88 / 2 / 110 |
| Mean Mitsake spread | -7.73 points/game |
| Standard error | 6.62 |
| Two-sided 95% t interval (df=199) | [-20.71, +5.25] |
| Mitsake score rate | 0.445 (95% interval [0.376, 0.514]) |

Seat-stratified descriptive means differed: Mitsake averaged +9.78 points when starting (54-45-1) and -25.24 when second (34-65-1). The scheduled seats are balanced, but this 35.02-point contrast is a notable diagnostic signal, not a preregistered causal estimate. It motivates an independent seat-swap replication before treating the pooled direct-match estimate as a stable strength characterization.

## Interpretation and next step

The result neither establishes a Macondo advantage under the frozen threshold nor supports Mitsake superiority. It does not measure general strength against other opponents, and the opponent version is the exploratory v0.13.9 transformer, not the official v0.13.8 EX-182 promotion court. Keep defaults, champion, and promotion status unchanged.

Preregister M501 as a fresh, paired seat-swap diagnostic against the same frozen opponent and EX-182 configuration. Each pair should use a common game seed with the agents' starting seats reversed; analyze within-pair spread differences and report the two seat-specific means. Do not pool M500 into the confirmatory estimate. Before launching, verify that the runner assigns the same initial tile draw stream across the two seat assignments; if it does not, classify the design as a randomized seat-stratified replication rather than claiming common-random-number pairing.

## Reproduction

Run the preregistered M500 EX043 command and environment documented in `M-500_macondo_tf_200game_characterization_preregistration.md`, from `mitsake/`. Raw outputs are `M-500_results.json` and `M-500_turns.jsonl`.

## Follow-up correction

The first attempted M501 seat-swap block was retired before analysis because its launch omitted the helper-specific `MACONDO_BOT_SIM_THREADS=1` setting. M501 seeds are consumed and must not be reused. M502 is the fresh preregistered continuation with the correct setting frozen; M500 remains standalone and is not pooled.
