# M-416 — M-300 spatial occupancy signal feasibility

**Status:** preregistered, offline diagnostic only  
**Question:** Do the M-300 training traces support a compact predictor of the opponent's next-play square occupancy that improves held-out Brier score over a training-prevalence constant?  
**Source motivation:** Del Solar's 2026 report attributes its largest reported gain to per-square next-move occupancy supervision. This experiment tests only whether a small Mitsake dataset has learnable spatial signal; it does not test the published architecture or playing strength. Source: https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/.

## Data boundary

Use M-300 training batches 01–04 (19 complete games) for fit and validation batches 01–02 (8 complete games) once for evaluation. Do not read M-299 data, M-300 test traces/manifests, M-301 test data, or panel outcomes beyond the train/validation final spreads already attached to those manifests. The audit `M-303_M300_spatial_target_data_audit.json` is the source of the frozen data scope. The signal runner reads no M-301 or test paths.

Each example is one in-pool teacher move followed by the next recorded same-seat turn. Apply the teacher move to the current board; target cells are the monotone new occupied cells on the next same-seat board (the intervening opponent move). Skip transitions whose teacher action is out of pool. This label is a proxy: it does not identify rack or draw information and can omit terminal/pass behavior.

## Frozen treatment

Fit one CPU logistic model with a shared linear logit across board squares, using fixed per-square features: normalized row/column, post-teacher-move occupied indicator, eight-neighbor occupancy fraction, row/column occupied fractions, normalized nearest occupied-tile distance, normalized bag count, board occupancy fraction, and clipped normalized current score difference. Use PyTorch float64, full batch BCE, 250 epochs, Adam learning rate 0.03, weight decay 0.001, torch seed 416001, deterministic CPU execution. Weight each training transition equally. No validation checkpoint selection or parameter tuning.

Baseline: a constant probability equal to the training-set target occupancy prevalence, applied to every square in validation. The primary metric is mean per-transition Brier score, then equally averaged across validation game groups.

## Preregistered prediction and decision rule

Prediction: the spatial model reduces validation game-macro Brier score by at least 0.002 relative to the training-prevalence constant. Compute paired game-cluster bootstrap intervals from the eight held-out game differences using 10,000 resamples and seed 4160001. A feasibility signal requires mean treatment-minus-baseline Brier <= -0.002 and bootstrap 95% upper endpoint <0. No repeated validation runs, tuning, or alternative metric gate.

Regardless of outcome, this is not evidence of strength. Eight validation games provide weak uncertainty resolution; a pass only supports registering a larger project-owned collection with a new untouched test split. A failure means this compact model/data combination did not demonstrate the preregistered signal; it does not falsify spatial supervision with larger data or a different model.

## Integrity, exclusions, and stop conditions

Require exact trace row counts/hashes from M-303 audit, exact teacher-action identity for all included examples, valid board shape, no board removals/overwrites in transitions, and disjoint train/validation game keys. Minimum: 150 training transitions and 60 validation transitions across at least 7 validation games. Any failure stops before fitting and is reported as feasibility failure. Preserve the sealed test boundary.

No engine changes, strength matches, default/champion changes, EX-182 changes, commit, or promotion. Freeze this protocol and runner hash before fitting.
