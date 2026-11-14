# M487 results — default vs self-play Macondo transformer

**Disposition: the source-derived transfer hypothesis is directionally consistent but inconclusive.** The self-play model had a lower mean Mitsake spread on matched seeds, but the paired interval includes zero. No opponent-wide or Mitsake strength claim follows.

## Integrity

- Ten paired fresh seeds `20268213-20268222`; each seed was played once against each model with identical Mitsake settings and matching seat assignment: **20/20 games completed**, zero truncations.
- Macondo v0.13.9 (`8a2a24b`), `FAST_ML_BOT`, NWL23, CPU ONNX Runtime 1.29.1. Arm A used `macondo-tf`; Arm B used `macondo-tf-selfplay`. The model name was the sole opponent configuration change.
- All 25 frozen inputs passed SHA-256/size checks before collection. Freeze: `M-487_implementation_freeze.json`.
- Raw panel artifacts: `M-487-default_results.json`, `M-487-default_turns.jsonl`, `M-487-selfplay_results.json`, and `M-487-selfplay_turns.jsonl`.

## Primary paired result

For each common seed, compute `selfplay spread - default spread`; negative means the self-play bot scored better against Mitsake.

- Paired mean: **−30.7 points/game**; standard error **23.86**; preregistered paired t95 interval (df=9): **[−84.68, +23.28]**.
- Paired differences were negative on **7/10**, positive on **2/10**, and zero on **1/10**.
- The interval includes zero, so the model comparison is **inconclusive**. The data do not establish that self-play is a tougher opponent for Mitsake.

Per-arm summaries:

| Opponent model | Mitsake wins | Mean spread | t95 interval (df=9) |
| --- | ---: | ---: | ---: |
| `macondo-tf` | 6/10 | +49.5 | [−43.94, +142.94] |
| `macondo-tf-selfplay` | 7/10 | +18.8 | [−48.69, +86.29] |

The direction matches the hypothesis and Macondo's reported head-to-head reversal, but uncertainty is large. The ten paired seeds are not enough to separate model identity from Scrabble outcome noise.

## Compute and reporting note

Panel wall time was 206.0s for the default model and 202.6s for self-play. The turn logs contain 244 and 252 decisions respectively. Per-decision end-to-end times, including helper/model loading, were:

| Arm / agent | Median ms | p90 ms | Maximum ms |
| --- | ---: | ---: | ---: |
| Default / Mitsake | 671.5 | 1,280.9 | 2,043.4 |
| Default / Macondo | 973.9 | 997.6 | 1,128.7 |
| Self-play / Mitsake | 619.0 | 1,277.4 | 2,084.4 |
| Self-play / Macondo | 973.4 | 1,001.4 | 1,036.9 |

As in M486, the generic panel JSON's `spread_ci95` is a normal approximation. This report uses the preregistered paired t interval calculated from the archived per-seed outcomes; the JSON is unmodified.

## Research update

The M303 transformer-training path remains blocked by the lack of Mitsake-owned large-scale training data. M487 needed no training or imported model: it tested the external opponent pair directly. The remaining strategic gap is whether Mitsake's EX-182 baseline competes with Macondo's newer inference-enabled simming bots, which combine rack inference and search and may be a stronger frontier than either static transformer. Next, audit and time one v0.13.9 `SIMMING_INFER_BOT` call, then register a fresh capped game screen if feasible.

The official v0.13.8 ladder, EX-182 definition, promotion gates, and champion defaults remain unchanged.
