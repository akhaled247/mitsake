# M664 preregistration: selected-action terminal W/D/L prediction

**Status:** Frozen before reading M658 data rows/outcome labels or reserving/collecting fresh seeds.  
**Date:** 2026-11-15.  
**Primary family:** Evaluation, utility, learned value models (streak 1).  
**Secondary family:** Data and empirical behavior.  
**Lineage:** M659 established synthetic CPU feasibility for factorized state/action scoring; M660's complete-support action imitation remains unexecuted behind a service-availability boundary. M664 changes the target from action imitation to the realized terminal outcome of the logged action. It does not modify M660.

## Hypothesis and causal limits

Can the M659 factorized root/action model predict an actor's eventual game result from a legal state and the action actually selected, with better held-out game-level log loss than a simple score/phase baseline? The model is trained only on observed state/action pairs and their trajectory terminal result. The proposed mechanism is that board, rack, public unseen-tile, action, and phase context explain outcome beyond current score and bag phase.

This target is policy-selected and trajectory-dependent. It cannot identify counterfactual action values for unplayed candidates. A positive prediction result is only model adequacy; it is not a Scrabble strength gain. A separate fresh direct-strength experiment is mandatory before any strength claim or production integration.

## Frozen data allocation

- **Training only:** M658 Stage 0 retry1, all games/turns from seeds 20283228-20293227. The existing frozen M658 manifest reports 10,000 games and 229,165 turns; the M664 target builder may read terminal outcomes only after this preregistration, source freeze, and input-integrity checks. No M658 game may enter validation, test, bootstrap resampling, checkpoint selection, or strength matches.
- **Validation:** Reserve 300 fresh HASTY_BOT-vs-HASTY_BOT NWL23 games at seeds 20294128-20294427, domain-separated by `SHA256(UTF8("M664:game-seed:<decimal-id>"))`, unpadded base64url, 8 threads, deterministic, no seat swaps, single collection attempt, 3,600-second cap. Validation selects checkpoints and can expose pipeline/runtime failures.
- **Sealed test:** Reserve 300 fresh games at seeds 20294428-20294727 using the same frozen M664 seed derivation and collection settings. Do not read score/outcome/rack/action fields until model checkpoint, target builder, metric code, and source/data hashes are frozen after validation. No retry, replacement, filtering, or split movement.
- M660 validation seeds 20293828-20294127 and its original/retired validation and sealed-test blocks are excluded. No M660 artifact is a model input. Each game ID belongs to exactly one M664 split; the game is the unit for splits and uncertainty estimation.
- These are supervised-data seeds, not competitive-match seeds. No external Macondo strength seeds are reserved by M664.

## Target construction and leakage controls

Use a frozen M664 builder based on the independently maintained M657 replay/feature path and NWL23. For each game, verify unique ID and complete turn coverage; map `p1`/`p2` actor IDs to ordered summary scores using the pinned Macondo source semantics; replay every logged play from the pre-move state; validate the move against the current rack, logged score, tile inventory, final per-player totals, and game/turn identity. Derive actor-relative target `win=0, loss=1, draw=2` from terminal summary scores only after replay succeeds. Reject the entire split on any mismatch; do not filter bad games.

Features at a decision may use only the pre-move public board, acting player's logged rack, public unseen-tile counts, current scores, bag count, ply, scoreless-turn count, and the candidate action representation. Exclude terminal/final scores, winner, future actions, future racks, `oppscore`, post-move `leave`, and logged equity. Keep one row per observed decision and preserve game ID. No synthetic outcome labels are assigned to unplayed actions.

## Model, baseline, and training

- Treatment: M659's independently authored 2-layer width-64 root encoder and sparse action representation with the existing three-logit W/D/L head. Train only the logged action's logits with categorical cross-entropy against that acting player's game outcome. The training example is `(pre-move state, logged action, actor-relative terminal W/D/L)`; do not train other legal actions against that label.
- At inference, generate complete legal actions using native legal move generation plus exchanges and pass, score each state/action independently, and rank by `P(win) + 0.5*P(draw)`. This ranking is exploratory opt-in and is not treated as counterfactual value evidence. Measure full decision latency, action legality, determinism, and exact action ordering.
- Baseline: multinomial logistic regression fit on M658 training rows only, with exactly four preregistered pre-decision features: actor score margin, bag tile count, ply, and consecutive scoreless turns. Continuous features use fixed scaling from the M657 schema; no post-hoc feature selection. This is an intentionally simple calibration baseline, not a competitive bot.
- Train three initializations (66401-66403), AdamW lr `3e-4`, weight decay `1e-4`, batch size 256 observed action rows, maximum 10 epochs, deterministic shuffling, no mixed precision, no pretrained weights, no Macondo models/weights. Use one local CUDA device if available; otherwise CPU is allowed only if the same total training cap of 14,400 seconds is respected and actual device is recorded. Select earliest minimum validation NLL per initialization, then lowest validation NLL; tie-break by initialization ID. Freeze one checkpoint before test access.
- Stop at 14,400 seconds aggregate training time, 1 GiB peak host memory for inference, or any correctness/integrity failure. No budget extension after validation inspection.

## Metrics, gates, and falsification

- Primary: game-weighted mean NLL over observed validation/test turns, where each game contributes equal total weight regardless of turn count. Compare logistic baseline NLL minus treatment NLL with a paired game-cluster bootstrap (10,000 resamples; seed 6645001); report two-sided 95% interval.
- Adequacy gate on sealed test: treatment improvement point estimate at least `0.02` nats/decision and 95% lower endpoint greater than zero; all replay, label mapping, and split integrity checks pass. Validation is for checkpoint selection only; it cannot substitute for the sealed-test gate.
- Secondary: multiclass Brier score; descriptive calibration by phase buckets `bag_count in [0,9]`, `[10,20]`, `[21,100]` and score-margin buckets `<=-100`, `(-100,+100)`, `>=+100`; W/D/L class prevalence; deterministic observed-action outputs; and logged-action context. Secondary metrics do not replace the NLL gate.
- This falsifies the registered predictive mechanism if the sealed-test NLL gate fails with valid integrity, the training cap prevents a candidate, or the candidate fails inference/runtime/correctness gates. A malformed target/replay is an implementation failure, not evidence against learning. Never tune on test labels.
- A pass supports only held-out prediction adequacy under HASTY_BOT self-play. It authorizes a fresh three-family slate and separately preregistered direct-strength panel under the existing frozen EX-182 court and compute/promotion rules. It authorizes no defaults, champion, ladder, or EX-182 changes.

## Preregistration controls and provenance

Before any M658 data-row read, freeze hashes for the target builder, trainer, evaluator, tests, feature schema, model, dependency lock, Macondo executable/lexicon, M658 source manifests, and this preregistration. Preserve all failed attempts and retire each fresh seed block after one attempt. Record actual reads; do not claim labels unopened after target construction starts.

External source references: pinned Macondo v0.13.8 source at `.tools/macondo-src/automatic/automatic_utils.go` (game summaries use `PointsForNick("p1")`/`p2`, with headers in configured player order); no Macondo implementation or learned weights are copied. Model source: `mitsake/scrabble_engine/factorized_value.py`. Feature/replay reference: `mitsake/scripts/m657_dataset.py`.
