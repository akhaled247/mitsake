# M660 preregistration: factorized complete-support action policy

**Status:** Preregistered design; collection/training have not started. Date: 2026-11-15.  
**Family:** Evaluation, utility, learned value or policy models (first substantive test after Compute streak 2).  
**Lineage:** M658 scale-aware transformer feasibility -> M659 root/action factorization -> M660 listwise action-policy learning. M659 was infrastructure-only and does not count as a substantive Evaluation result.

## Question and hypothesis

Can the M659 factorized root encoder and sparse action head learn to rank the complete legal Scrabble action set from HastyBot decisions, and retain action-prediction gain on fresh game groups? The treatment scores every legal play, exchange and pass from one root encoding and an action delta. The policy output is a scalar logit per action, trained with listwise cross-entropy against the observed HastyBot action. Four per-square placement heads receive a fixed auxiliary target from the chosen move. The proposed mechanism is shared root computation plus action-conditioned ranking under complete legal support; the comparison is game-held-out policy prediction, not playing strength.

This is materially different from the failed M658 per-candidate 8-layer inference configuration and from tuning existing search parameters. It does not claim that imitating HastyBot improves competitive strength.

## Frozen data allocation

- **Training only:** All 10,000 games and 229,165 turns in the M658 corrected Stage 0 pilot (`M-658_stage0_retry1_data/M658-stage0-retry1.txt`, `games-M658-stage0-retry1.txt`). These logs are assigned explicitly to training; none may be used for validation, model selection, test, or strength evaluation. Use observed actions only. Do not use final scores or outcomes as labels.
- **Validation:** 300 fresh NWL23 HASTY_BOT-vs-HASTY_BOT games, seed IDs 20293228-20293527. Seed bytes are `SHA256(UTF8("mitsake:M660:game-seed:<decimal-id>"))`, encoded as unpadded base64url for Macondo. Use eight autoplay threads, no seat swaps, and a 3,600-second collection cap. Used for epoch selection and runtime/adequacy diagnostics.
- **Sealed test:** 300 fresh games, seed IDs 20293528-20293827, with the same M660 domain-separated seed derivation. Do not reserve/collect or inspect until source, preprocessing, hyperparameters, epoch-selection rule, and selected checkpoint hash are frozen after validation. No replacement, retry, outcome filtering, or split movement.
- Each game is one statistical cluster. The gameID sets must be pairwise disjoint; validation/test cannot share source trajectories or model-training examples. The training pilot IDs are disjoint from both fresh blocks.
- These are dataset/action-prediction seeds, not Macondo competitive-match seeds. No direct competitive panel is part of M660.

## Data construction and correctness

Use the pinned local Macondo v0.13.8 HASTY_BOT autoplay and the domain-separated seed derivation already recorded for M658. Stream turn logs game by game; retain only the current game's replay state and small game-ID integrity tables. Reconstruct board, acting rack, public unseen multiset, scores, bag count, phase and scoreless-turn count. Use the existing M657 feature definition and NWL23 lexicon. Generate complete legal actions with the native Rust enumerator plus every legal exchange and pass. The logged action must map to exactly one generated action by canonical placement/blank identity, or exchange multiset, or pass. Abort on any mismatch, replay score mismatch, inventory violation, missing/duplicate game ID, or incomplete action support.

For each training epoch, select exactly one turn uniformly per training game using frozen deterministic RNG seeds 66001-66006 (one selection pass per seed). This gives at most 60,000 root examples over six passes, preserves game grouping, and avoids loading a full expanded candidate matrix. Stream examples and candidate tensors; do not materialize the complete candidate corpus. Validation and test score every complete logged turn. Candidate ordering must be preserved from move generation through logits and target lookup.

## Model and training treatment

- Start from the independently authored M659 2-layer, width-64, 254-token root encoder and action representation. Replace its three-class candidate head with one scalar action logit. Keep four per-square placement heads for the registered auxiliary target. No pretrained weights, Macondo model/weights, or external training data.
- Primary loss: cross-entropy over all legal actions at a root, target the observed HastyBot action. Four auxiliary 225-square maps target (1) every newly placed tile, (2) horizontal placements, (3) vertical placements, and (4) blank placements; all are zero for exchange/pass. Average their binary cross-entropies and use weight 0.10 relative to policy loss. No outcome labels or game-final scores.
- Three independent initialization seeds 66001, 66002, 66003; AdamW, learning rate 3e-4, weight decay 1e-4, batch size 1 root (complete action set), no mixed precision. Six passes maximum. Save resumable checkpoints and per-pass train/validation metrics.
- Select the earliest epoch with minimum validation action NLL for each initialization. Among the three frozen candidates, select the one with lowest validation NLL; deterministic tie-break by initialization seed. This single checkpoint is frozen before test access. No test-time ensembling.
- Resource cap: one T4, at most 14,400 seconds total GPU execution across the three initializations; one resumable run per initialization, no silent CPU/GPU substitution. Track examples, legal candidates, throughput, wall time and peak GPU/host memory. If the budget expires, preserve checkpoints and classify adequacy as incomplete; do not extend the cap after viewing validation results.

## Baselines and metrics

Primary metric is mean negative log probability of the observed action, paired by game against a uniform distribution over the same complete legal action set. Report NLL improvement `uniform - model` in nats per decision and a two-sided 95% game-cluster bootstrap interval (10,000 replicates, seed 6605001). Secondary metrics: exact top-1 action agreement with HastyBot; agreement of the static GreedyAgent action with HastyBot; calibration by legal-action-count and game-phase bins; coverage/integrity; complete-path decision latency.

Validation may select the checkpoint and identify a pipeline/runtime problem. The sealed test is opened once after checkpoint and analysis code hashes are frozen. On test, the model is considered prediction-adequate only if the cluster-bootstrap 95% lower endpoint for `uniform NLL - model NLL` is greater than **0.25 nats/decision**, model top-1 agreement exceeds the frozen GreedyAgent baseline with a 95% game-cluster lower endpoint above zero, all logged actions map exactly to legal support, and the M659 full-path runtime gates remain satisfied (p95 <=250ms, max <=500ms; peak working set <=1GiB). No threshold, sample, baseline, or metric changes after validation/test inspection.

The 0.25-nat and top-1 criteria test whether the model captures useful opponent-policy structure, not whether it is strategically stronger. Passing authorizes a new three-family slate and a separately preregistered direct-strength experiment; it does not authorize production integration, default changes, champion promotion, or EX-182 modification.

## Falsification and stop rules

The hypothesis is rejected for this data/model recipe if validation fails to produce an adequately trained candidate within the frozen compute budget, sealed-test NLL does not meet its lower-bound threshold, top-1 does not beat GreedyAgent, complete-support replay fails, or the runtime/memory gate fails. If the input support or target mapping is invalid, classify the run as implementation/correctness failure and preserve artifacts; do not interpret it as a negative learning result. One failed study is not retuned on its test data.

## Provenance and reproduction

Training pilot is the M658 corrected ID/header-validated NWL23 HASTY_BOT self-play artifact, now explicitly allocated to training. Validation/test use the same pinned local Macondo version and frozen HASTY_BOT configuration with fresh seed IDs above. Source-level inspiration is the shared-position / per-square auxiliary-head design described in [Del Solar (2026)](https://cesardelsolar.com/posts/2026-10-18-transformer-scrabble/); the factorized sparse-action policy is independently authored. Macondo source inspected for algorithmic behavior is GPL-3.0; no Macondo code, weights, or model were copied. Preserve source hashes, configs, seed manifests, raw logs, validation checkpoint-selection record, sealed-test outputs, bootstrap draws, and exact reproduction commands in the AI Vault.
