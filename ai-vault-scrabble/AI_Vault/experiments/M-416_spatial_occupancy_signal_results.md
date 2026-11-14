# M-416 — Compact spatial occupancy signal check

**Disposition:** feasibility signal not demonstrated; no strength inference  
**Data:** M-300 training only (19 complete games) and validation only (8 complete games). M-301 and M-300 test data were not opened.  
**Motivation:** Del Solar's report says per-square next-move occupancy supervision gave its largest gain in a much larger training pipeline ([source](https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/)). This small experiment did not reproduce that result or architecture.

## Integrity and frozen procedure

The preregistration and runner were frozen before fitting. All six permitted trace hashes matched their manifests. Training/validation game keys were disjoint. There were 204 training and 90 validation in-pool transitions; zero in-pool action alignment errors. Three validation transitions were skipped because the later teacher action was out of the candidate pool. M-301 test paths were not read.

One CPU shared linear-logistic occupancy predictor used ten frozen spatial/state features and 250 full-batch epochs. It was compared once with a constant probability set to training target prevalence (0.01852). The metric was game-macro mean per-transition Brier score. The preregistered feasibility gate required mean Brier delta <= -0.002 and a game-cluster bootstrap 95% upper bound below zero.

## Result

- Model minus constant validation Brier delta: **+0.0000260** (model slightly worse).
- Game-cluster bootstrap 95% interval across eight validation games: **[-0.0001209, +0.0001678]**.
- The registered feasibility gate failed. Per-game differences were mixed: three games favored the model and five favored the constant baseline.
- Outcome is low-resolution: only eight independent validation groups. The model is a compact linear baseline, not the transformer/spatial-head model described in the source.

## Interpretation and next work

The data pipeline is usable for prototyping, but this model/data combination did not demonstrate transferable spatial prediction. The result does not falsify spatial supervision with a larger corpus or a richer architecture. Do not tune this model on these validation games, open M-301 test, run a strength panel, or integrate the model.

The next worthwhile question is data scale and label diversity: estimate the cost of generating substantially more project-owned games and whether a faster, clearly specified policy can create varied spatial targets. Register a new grouped train/validation/test split before collection. Keep the 2026 report's 36-million-position result as author-reported motivation, not an attainable requirement or independent benchmark.

## Artifacts

- Preregistration: `M-416_spatial_occupancy_signal_preregistration.md`
- Freeze: `M-416_implementation_freeze.json`
- Result: `M-416_spatial_occupancy_signal_results.json`
- Data boundary audit: `M-303_M300_spatial_target_data_audit.json`
- Runner: `mitsake/scripts/m416_spatial_occupancy_signal.py`

No engine code, champion, production default, EX-182 gate, or M-301 seal changed.
