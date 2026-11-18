# M656 square-token transformer resource feasibility

**Disposition:** corrected synthetic resource pilot passed all four frozen resource gates on one Colab Tesla T4. This is an infrastructure result only. It does not test Scrabble learning, move quality, playing strength, or whether spatial auxiliary targets help.

## Integrity and protocol

The first allocated T4 run completed its compute path but failed while resolving `__file__` in the notebook runner, before it wrote the result JSON. It emitted no metrics; notebook-output inspection verified only the NameError. The failed log is preserved. A source-only packaging correction and one permitted retry were preregistered before the fresh run. The retry used the frozen source hash, seed 65601, same T4 request, schedule, thresholds, and 900-second timeout. The result hash matches `M-656_implementation_freeze_v2.json`; the corrected Colab job completed and cleanup was confirmed.

Both arms used the same two cached batches of synthetic tensors. There were 100 warmup and 1,000 timed batch-32 training steps per arm, followed by 100 synchronized inference passes at batch 50 after 20 warmups. The value-only control and spatial-head treatment shared the 254-token, width-192, 8-block, 6-head transformer trunk. The treatment had four per-square heads and fixed 0.15 auxiliary loss weights.

## Results

| Measure | Value-only control | Four spatial heads | Frozen gate |
|---|---:|---:|---:|
| Parameters | 3,639,555 | 3,640,327 | descriptive |
| Training throughput | 695.33 examples/s | 658.65 examples/s | treatment >=500 |
| Treatment/control throughput | — | 0.94725 | >=0.80 |
| Timed training interval | 46.02 s | 48.58 s | descriptive |
| Peak allocated GPU memory | 587,480,064 B | 616,713,216 B | treatment <14 GiB |
| Batch-50 inference p50 | 22.15 ms | 22.56 ms | descriptive |
| Batch-50 inference p95 | 22.44 ms | 22.98 ms | treatment <=100 ms |
| Gradients / outputs finite | yes | yes | required |

All four treatment gates passed. At the observed synthetic throughput, six passes over one million examples would require about **2.53 hours** of training steps, excluding model evaluation, data transfer/loading, checkpointing, and validation. This extrapolation is a compute projection, not a measured end-to-end training run. The low memory use and modest auxiliary-head overhead support continuing to a fresh-data pilot.

## Limits and decision

The input tensors and labels were synthetic and repeatedly reused. Final losses are not predictive metrics. The run does not establish data-loader throughput, model convergence, calibration, spatial learning, or game strength. One successful T4 allocation does not guarantee future GPU availability. M417's 808 transitions remain inadequate, and its evaluation splits remain retired.

The feasibility result changes the next experiment choice by removing the model-training resource objection. Proceed to preregister a fresh, game-grouped NWL23 data-generation/training pilot with a value-only ablation and held-out analysis. Any game/strength test must use a new preregistration, fresh outcomes, matched compute, and the existing promotion court where applicable. No production default, champion, ladder, or EX-182 setting changed; no Macondo seed was reserved or used.

## Artifacts and reproduction

- Corrected selection and external source audit: `M-656_reselection_after_prior_artifact_audit.md`.
- Preregistration and packaging amendment: `M-656_transformer_feasibility_preregistration.md`, `M-656_preregistration_amendment_result_packaging.md`.
- Frozen source records: `M-656_implementation_freeze.json`, `M-656_implementation_freeze_v2.json`.
- Runner: `mitsake/scripts/m656_transformer_feasibility.py`; its corrected SHA-256 is `81884D6D6EA36AB09AFE257C1ADE5D718DC95D4B54763445962715932EDF5472`.
- Corrected raw output: `M-656_transformer_feasibility.json` (SHA-256 `2C3B4309235A7667CF851D80F46974F1C6675330979E73450447449761B88A68`).
- Failed first-attempt notebook: `M656-transformer-feasibility-log.ipynb` (SHA-256 recorded in the amendment); corrected run log: `M656-transformer-feasibility-corrected-log.ipynb`.
- Family classification amendment: `M-656_family_classification_amendment.md`. This synthetic feasibility pilot is infrastructure-only and does not change the substantive-family streak.
