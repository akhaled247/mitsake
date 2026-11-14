# M-418 — Expanded-corpus replication of spatial occupancy feasibility

**Status:** preregistered, implementation to be frozen before fit  
**Date:** 2026-11-11  
**Purpose:** Determine whether the unchanged compact M-416 occupancy model shows a predictive signal when trained on M-417's larger, fresh training split and evaluated once on its 15 held-out validation games.

## Hypothesis and mechanism

HY-M418: the M-416 null result came partly from too few independent game groups. A fixed shared logistic spatial head may learn opponent board-placement structure from the 60-game M-417 training split and generalize to 15 new validation games. Dense square labels could provide more local supervision than a single game-outcome label. This is a predictive feasibility hypothesis, not a claim about move quality or strength.

## External source and transfer boundary

Del Solar's October 18, 2026 report describes four training-only per-square heads: opponent's next placement, own next placement, and each conditioned on the eventual winner. The report attributes a large gain to those heads on roughly 36 million positions, with a fresh-seed/seat-reversal replication. Its proposed mechanism is denser board-geometry supervision shared with a value head. These are author-reported experiments, not independently reproduced by Mitsake. M-418 tests only whether one compact occupancy target is predictable on a much smaller corpus; it does not reproduce that architecture, data scale, targets, or playing-strength evaluation.

The Macondo training guide reports the same spatial-head treatment at 10% auxiliary gradient share and emphasizes that its strength result depended on a large streamed corpus. It also records that doubling games from 27M to 54M alone showed no measurable gain, while a later streamed run changed both distinct positions and training steps, leaving those factors confounded. Transferable mechanism: preserve a clean held-out game split and treat training-only spatial outputs as auxiliary supervision. Smallest test here: repeat the already frozen M-416 compact predictor unchanged on fresh M-417 groups. No source code, weights, or data are copied.

Sources, read 2026-11-11:

- César Del Solar, *From 52% to 58: A Transformer Static Evaluator That Plays Like a 2-Ply Sim*, 2026-10-18, https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/ (author report; current blog page, no immutable revision).
- Macondo `pytorch/TRAINING.md`, `pytorch/experiments.md`, and `pytorch/RUNS.md`, public `master` files at https://github.com/domino14/macondo (retrieved through raw.githubusercontent.com on 2026-11-11; branch commit was not exposed by the retrieved files). These document the specific recipe, data scale, evaluation, and confounds; their code and weights are not imported.

## Frozen data and boundary

Use only M-417 training batches 01–12 (60 complete game groups; seeds `20267165–20267224`) for fit and validation batches 01–03 (15 complete groups; seeds `20267225–20267239`) once for evaluation. Use the exact 15 trace hashes recorded by `M-417_train_validation_audit.json` and recheck each against its collection manifest. Training and validation game keys must be disjoint. Never open any M-417 test trace, test manifest, aggregate collection manifest, M-301 test data, or M-300 test data. No strength panel or terminal-spread target is used.

Each example is one in-pool teacher placement followed by the next recorded same-seat turn. Apply the chosen placement to the current board. The binary target for each of 225 squares marks new occupied cells on the next same-seat board, representing the intervening opponent placement. Skip out-of-pool actions and actions with no placements. Reject overwrites, malformed boards, chosen-action identity errors, or nonmonotone transitions.

## Frozen model and decision rule

Repeat M-416 without tuning: one shared linear logit over ten per-square features (normalized row/column, post-teacher-move occupancy, eight-neighbor occupancy fraction, row/column occupancy, nearest occupied-tile distance, normalized bag count, board occupancy fraction, and clipped score difference). PyTorch float64, deterministic CPU, full-batch binary cross-entropy, 250 epochs, Adam learning rate `0.03`, weight decay `0.001`, seed `418001`, and equal weight per training transition.

Baseline: training-target prevalence as a constant probability for every validation square. Primary metric: per-transition Brier score, averaged within each validation game and then equally across the 15 validation game groups. Primary contrast is model minus constant baseline. Use a paired game-cluster bootstrap with 10,000 resamples and seed `4180001`.

Prediction: primary contrast `<= -0.002` and bootstrap 95% upper endpoint `< 0`. A result missing either threshold is **signal not demonstrated**; no alternative metric, phase slice, threshold, or repeat fit may reverse the disposition. Minimum feasibility: at least 150 training transitions, 60 validation transitions, and 7 validation game groups. Any integrity failure stops before fitting.

## Interpretation and continuation

A pass supports only spatial occupancy predictability under this small linear model. It does not establish competitive strength, validate the author's transformer result, or authorize deployment. A failure indicates that this exact compact model and corpus did not meet the frozen gate; it does not falsify richer spatial supervision. Keep M-417's 15-game test sealed until a separate confirmation protocol and analysis implementation are frozen.

M-417 audit observed three decisions above the nominal 6-second teacher latency target (maximum 14.699 seconds), with zero reported depth-2 cap hits/fallback trials on those rows. This is a separately recorded runtime anomaly, not an exclusion rule for the already completed corpus and not an outcome used by M-418.

No Mitsake engine/default/champion change, EX-182 action, strength claim, commit, or promotion.
