# M-302 — Offline pairwise teacher-action ranker

**Status:** preregistered before model implementation or fitting  
**Date:** 2026-11-05  
**Type:** offline supervised mechanism evaluation; not a strength panel  
**Rung:** 13 remains blocked; no promotion evidence.

## Hypothesis

A deterministic, board-conditioned pairwise ranker trained on high-budget teacher choices can order held-out legal candidates better than static equity. If it does, the learned preference can become one component of a later integrated Rust strength package. This offline result alone cannot establish Scrabble strength or clear a ladder rung.

This follows the pairwise-ranking mechanism surveyed in M-298 and Agarwal's *Evaluation Function Approximation for Scrabble* ([arXiv:1901.08728](https://arxiv.org/abs/1901.08728)). M-298 reports that raw-board input outperformed feature-only ranking in that study and warns about overfitting. The current corpus is small by board-game standards, so this first model is deliberately compact and heavily regularized; it must beat a frozen baseline on whole held-out validation games before a strength implementation is considered.

## Frozen data

- **Training only:** M-299 labeled pilot `20265916-20265920` plus M-300 training `20265921-20265939` (24 whole-game groups total).
- **Model selection only:** M-300 validation `20265940-20265947` (8 whole-game groups).
- **Never read for this experiment:** original M-300 test `20265948-20265955` (retired after audit access) and sealed M-301 replacement test `20265956-20265963`.
- Skip decision rows whose teacher action is marked out-of-pool. Use all chosen-versus-unchosen candidate pairs from each remaining decision, giving each decision equal total weight so large candidate slates do not dominate.
- Preserve group splits by whole seed/game. Use the existing JSONL and manifests; do not alter labels or regenerate teacher choices.

## Intervention and model

Train a deterministic linear pairwise-logistic ranker over this frozen feature map:

- Candidate base features: score, static equity, leave value, exposure penalty, tiles used, bingo, main-word length, normalized start row/column, center distance, vertical flag, placement count, leave size, leave vowel/consonant/blank counts, leave S/Q/Z/J/X counts, and static-equity-minus-score.
- Public-state features: bag fraction, board occupancy, score lead, opponent rack size, acting-rack vowel/blank counts, unseen vowel fraction, board blank fraction, and tile-count turn-progress proxy.
- Candidate-by-state interactions: every candidate base feature multiplied by bag fraction, board occupancy, score lead, behind/ahead indicators, open-board indicator, and endgame-bag indicator.

Do not use hidden information, teacher latency, search diagnostics, lexical action IDs, or game outcome fields as model features.

Standardize candidate features from in-pool training rows only. Fit with deterministic full-batch gradient descent on the per-decision mean pairwise logistic loss for 200 epochs, learning rate `0.1`, and L2 coefficient `0.01`. Select a checkpoint by validation pairwise log loss, with a deterministic tie-break to the earlier epoch. No architecture, feature, or optimizer changes after validation results are viewed. Store weights, means/scales, feature-name list, epoch, source hashes, and exact configuration in the frozen model artifact.

## Baseline and metrics

The baseline ranks the same legal candidates by recorded `static_equity` descending, using original candidate order only for exact ties. For baseline pairwise log loss only, convert equity-point margins to logits using a frozen 10-point temperature; this affects no ordering metric. On validation, report:

1. **Primary:** decision-macro mean pairwise accuracy over every in-pool teacher-choice versus unchosen-candidate pair.
2. **Secondary:** decision-macro pairwise log loss, teacher-choice reciprocal rank, and top-1 teacher agreement.
3. Candidate counts, eligible decisions, groups, exact ties, and per-seed metrics.

Fit the baseline-free model only on training data. Use validation solely for early-stopping checkpoint selection and the registered comparison. A validation win requires at least **+3 percentage points** pairwise accuracy versus static equity and no worse mean reciprocal rank; otherwise mark offline model utility as not demonstrated. This gate routes work only and is not a strength claim.

## Freeze and replacement-test boundary

Before opening the M-301 replacement test rows, freeze and hash the feature code, training code, weights, normalization, selected epoch, inference code, and test evaluator. Do not use replacement-test output to alter any of these. The final test is a one-time report of the registered metrics only. If a post-test change is desired, register a new untouched test cohort first.

If validation does not meet the gate, stop the learned-ranker path and survey a different mechanism. If it does, port this exact frozen scoring function to Rust, verify Python/Rust feature and ranking parity, run a release build and focused correctness checks, then preregister an integrated strength package on fresh exploration seeds. For that later trial use the post-EX-239 exploration budget, match and report actual treatment/control compute, replay completed games, and keep official promotion frozen on EX-182.

## Reproducibility and limits

The fitting implementation must be deterministic and dependency-light. Record interpreter/version, source and data hashes, command, seed/group counts, train/validation loss curves, runtime, and model hash. The replacement test must not appear in command arguments, logs, or training-process file opens before freeze. No pytest or panel may run concurrently with a Macondo strength panel. No benchmark seeds are consumed by this offline fit.
