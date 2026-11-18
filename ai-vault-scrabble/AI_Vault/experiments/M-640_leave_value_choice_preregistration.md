# M640 preregistration: leave-value coefficient in opponent action likelihood

**Date:** 2026-11-15. **Primary family:** Data, opponent characterization, and empirical behavioral models. **Class:** held-out action-prediction diagnostic; no strength claim.

## Hypothesis

For Macondo v0.13.9 `SIMMING_BOT` high-bag plays, a single training-fitted coefficient on leave value improves held-out action log likelihood over the confirmed static-equity model. This tests whether Mitsake's NWL23 KLv2 leave values are correctly scaled for this opponent. It does not test whether integrating the likelihood improves rack inference or playing strength.

For each legal play `m`, define `leave(m) = static_equity(m) - immediate_score(m)` under NWL23's KLv2 path. The candidate likelihood is a stable softmax of `(immediate_score + gamma * leave) / 6`. The baseline is the fixed T6 high-bag likelihood, equivalent to `gamma=1` and `T=6`. The phase, temperature, legal action support, and all other choices stay fixed.

## Cohorts and fitting

- Development: 60 fresh NWL23 games, seeds **20270983-20271042**, pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread, repository venv, and the same 16-ply cutoff and 12-second helper context as M638. Alternate Mitsake's seat by game index. Hard cap: 3,600 seconds.
- Split before scoring by frozen seed/game index: first 30 games for fitting; final 30 games held out. No game or action appears in both sets.
- Score only uniquely replayed legal Macondo plays with `bag_count_before >= 10`; omit exchanges and passes, but validate and count both excluded action types. Use the recorded Macondo rack only in the offline replay/scorer to reconstruct the legal action set. Never read or export the Mitsake search rack.
- Fit one `gamma` from `{0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2}` by maximizing the equal-game-weighted mean training log likelihood. Ties prefer the gamma nearest 1, then the lower gamma. No phase, temperature, feature, or threshold fitting is allowed.
- Training fit requires at least 20 complete training game groups and 150 eligible legal high-bag plays; otherwise classify development as infeasible and do not collect confirmation.
- Development validation is eligible only with at least 20 complete held-out games and 150 legal high-bag plays. If the fitted gamma is 1, or support is below either minimum, stop without confirmation.
- If all frozen development advancement gates pass, collect 20 independent confirmation games on seeds **20271043-20271062**, with the same 16-ply/setup constraints and a 1,800-second cap. Freeze the training-selected gamma before confirmation; do not refit.

## Metrics and decisions

Primary metric is equal-game-weighted held-out log-likelihood gain, candidate minus fixed gamma=1/T6 baseline, in nats per play. Report per-game deltas and a deterministic 20,000-replicate game-cluster bootstrap 95% interval.

- Development advances only if the validation mean is at least **+0.02 nats/play**, the 95% lower endpoint is above zero, gamma differs from 1, and all support/integrity gates pass.
- Confirmation supports predictive transfer only if the same frozen gamma has mean gain at least **+0.02 nats/play**, 95% lower endpoint above zero, at least 15 complete game groups, and at least 100 eligible plays. An upper endpoint at or below zero is evidence against this frozen model; other misses are inconclusive or infeasible.
- Any helper failure, illegal/ambiguous replay, rack-leak, hash mismatch, incomplete game, or hard-cap breach invalidates the launched block and retires its seeds. No retries, replacements, pooling, or post-result threshold changes.
- The candidate stays offline. No posterior, search, reply-policy, strength, EX-182, default, champion, or promotion change is authorized.

## Source and implementation audit

The repository's M632 scorer replays each legal move from the observed Macondo acting rack, stores immediate scores and static equities, and rejects search-rack telemetry. `scrabble_engine.evaluate.equity` uses the pinned Macondo v0.13.9 NWL23 KLv2 leave table for this lexicon; on that path it does not apply the non-KLv2 board-exposure penalty, so equity minus score isolates leave value. M640 must freeze and verify the active KLv2 file and evaluator implementation before collection. Add a deterministic identity check that `equity == score + leave_value` for all replayed NWL23 legal plays in the diagnostic fixtures.

M615's online archetype mixture (score/T8, equity/T4, equity/T8) missed its +0.02 nats/play development gate; that mechanism is withdrawn and must not be repeated. M640 instead fits one linear coefficient on the leave term while holding the likelihood family and phase fixed. Richards and Amir's prior-times-action-likelihood formulation motivates why choice calibration can affect rack beliefs, but M640 tests only action prediction. Their older Quackle/TWL06 evaluation is not evidence about current Macondo behavior. No external code or data are copied.

## Required order and artifacts

1. Freeze this preregistration, exact source/runtime/KLv2 hashes, dedicated collector/scorer, seed split, and bootstrap seed before running either cohort.
2. Run legality, replay, leave-identity, rack-isolation, split, and stable-log-softmax checks before collection.
3. Collect and verify the complete development block before fitting once on training games and evaluating once on validation games.
4. Launch confirmation only if every registered development advancement gate passes; freeze gamma and confirmation inputs before collection.
5. Preserve all raw panel/turn/log/analysis artifacts. Record each failed gate without changing the estimand.

No M638 or M639 games, rack labels, or outcomes are inputs. The M639 partial stream is not to be scored or reused. Seeds are reserved only after this preregistration is recorded.
