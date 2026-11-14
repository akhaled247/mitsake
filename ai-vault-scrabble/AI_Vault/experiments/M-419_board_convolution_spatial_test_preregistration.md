# M-419 — Public-board convolution for sealed spatial occupancy confirmation

**Status:** protocol registered; implementation must be frozen before test access  
**Date:** 2026-11-11  
**Purpose:** Test whether a compact spatial convolution, with local board-pattern and public tile-composition inputs, predicts opponent next-play occupancy on M-417's untouched 15-game test split better than the training-prevalence constant.

## Hypothesis and mechanism

M-416/M-418's ten-feature linear head had effectively zero held-out Brier gain, even after the training split grew to 60 games. The linear representation cannot express interactions among neighboring letters, premium-square geometry, current rack composition, and remaining public tile counts. A small convolution with shared local filters and D4 board-symmetry augmentation may learn useful word-lane and placement patterns from the public board while using the same spatial target.

This is a high-risk predictive experiment. It does not predict move value and is not a playing-strength experiment.

## External source and transfer

Del Solar's October 2026 report says four per-square heads sharing a transformer representation improved its value net on a very large self-play corpus. Macondo's public training recipe identifies the spatial outputs as training-only auxiliary heads and specifies an approximately 10% gradient share; its experiment record indicates the cited model used tens of millions of positions. That work motivates dense, shared spatial representation learning, but does not establish that an isolated CNN or a corpus of this size will work.

Transfer to test: translation-shared local filters over letter-identity and premium-square planes, augmented by public unseen-tile and own-rack count planes. D4 transformations are valid because the standard board's premium layout and tile rules are invariant under the eight rotations/reflections. No Macondo code, model, weights, or data are copied. The experiment will test the entire predeclared feature/model package once.

Sources, read 2026-11-11:

- Del Solar, *From 52% to 58: A Transformer Static Evaluator That Plays Like a 2-Ply Sim*, 2026-10-18, https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/ (author-reported; current page, no immutable revision).
- Macondo public `master` training recipe and experiment logs: https://raw.githubusercontent.com/domino14/macondo/master/pytorch/TRAINING.md, https://raw.githubusercontent.com/domino14/macondo/master/pytorch/experiments.md, https://raw.githubusercontent.com/domino14/macondo/master/pytorch/RUNS.md (retrieved 2026-11-11; commit unavailable from fetched raw files).

## Data boundary

Fit on M-417 training batches 01–12 only (60 complete groups, seeds `20267165–20267224`). Evaluate once on M-417 test batches 01–03 only (15 complete groups, seeds `20267240–20267254`). Do not read M-417 validation traces or manifests in this experiment, and do not reopen M-300/M-301 test data. The separate M-418 validation result is cited only as the reason for changing representation; it is not an input to this fit, model selection, or metric calculation.

The M-417 test paths may be opened only by the frozen runner after this protocol, runner, model, optimization, metric, and analysis code are hashed. No test trial, repeat fit, model selection, or adjustment follows the result.

Examples and targets use the M-416 definition: from an in-pool selected teacher placement, apply the placement to the current board and mark new occupied squares on the next recorded same-seat board. Skip out-of-pool actions and actions without placements. Reject illegal placements, action identity errors, board overwrites, or nonmonotone transitions.

## Frozen feature encoder and model

Build 91 public-information feature planes at 15×15:

- 27 tile-identity planes for A–Z and blank, plus four standard premium-square planes;
- 27 broadcast planes of public unseen tile counts divided by 100;
- 27 broadcast planes of the observed own-rack tile counts divided by 7;
- six broadcast scalars: bag count/100, opponent rack size/7, clipped current-player score difference/1000, player seat, consecutive zero turns/6, and occupied-board fraction.

The state board is after the teacher placement. Rack/count/scalar features come from the current decision's public state; no subsequent row's features are used. This intentionally avoids using post-opponent information. The output is one logit per square.

Model: `Conv2d(91,16,3,padding=1) + ReLU`, `Conv2d(16,16,3,padding=1) + ReLU`, then `Conv2d(16,1,1)`. No pooling, hidden-state input, or learned pretrained weights. Apply all eight D4 rotations/reflections to training inputs and targets only.

Fit once on all augmented training transitions with PyTorch float32, deterministic CPU, one thread, shuffled mini-batches of 64, 50 epochs, Adam learning rate `0.001`, weight decay `0.001`, seed `419001`. No validation or checkpoint selection. Any training failure ends the experiment; no retry with changed hyperparameters.

## Metric, uncertainty, and gate

Baseline: constant probability equal to the training-set target prevalence. Primary metric: per-transition Brier score, averaged within each test game and then equally across 15 game groups. Primary contrast is model minus constant. Use a paired game-cluster bootstrap with 10,000 resamples and seed `4190001`.

Prediction: test contrast `<= -0.002` and bootstrap 95% upper endpoint `< 0`. Both conditions are required. Otherwise, the registered signal is not demonstrated. No alternative metric, phase slice, threshold, or repeat may reverse the result.

Require 150 training transitions, 60 test transitions, and at least 7 test game groups; all registered games and batch hashes must verify. Integrity failures stop before model fitting or test scoring.

## Interpretation and stop

A pass is only evidence that this compact spatial predictor transfers to held-out M-417 games. It is not strength evidence. A failure rejects this particular board-convolution package at the collected data scale; it does not falsify the much larger shared-trunk auxiliary-head result.

After this one test use, the M-417 test split is retired. No follow-up tuning, engine integration, strength panel, champion/default change, EX-182 action, commit, or promotion is authorized by M-419.
