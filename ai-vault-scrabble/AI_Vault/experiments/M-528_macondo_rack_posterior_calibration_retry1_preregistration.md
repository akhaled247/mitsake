# M528 preregistration: calibrate the softmax rack posterior against replayed racks

**Date:** 2026-11-13. **Class:** retrospective development diagnostic; no strength or promotion inference.

## Hypothesis and transfer

The active one-step softmax opponent-rack posterior (`observed_play_softmax_native_budgeted_posterior`) predicts the hidden Macondo rack's tile composition better than the uniform distribution over the public unseen multiset after an observed opponent play. This tests a necessary mechanism for using inference, not whether inference improves move choice. Richards and Amir's Scrabble model used Bayesian likelihood of the opponent's observed play to reweight possible rack leaves; its Quackle 0.91 experiment reported +5.2 points over 630 games, a different opponent and rules/evaluator generation. Current Mitsake Macondo ablations M494/M495 were inconclusive and opposite in sign, so the historical strength result is motivation only, not evidence for this domain.

## Frozen data and reconstruction

- Use every trace row from both completed M527 arms (seeds 20269668-20269677); no outcome-based position selection. These are already opened development data and cannot serve as independent confirmation.
- Replay each game's recorded legal actions from its seed. Before timing posterior updates, require every pre/post board, score, bag count, rack size, player, and recorded search-seat rack to match. Abort that game on the first mismatch; do not repair or selectively drop turns.
- At each search-seat turn with a prior own play and one intervening opponent action, call the current softmax posterior implementation with its production settings: 64 particles, temperature 3.0, normalized batch softmax, deadline-aware native likelihood, 500ms limit, batch size 64. The model receives only public views and the prior own view/move. The replayed hidden Macondo rack is read only after the posterior returns, for scoring.
- Include every eligible turn, including timed-out/fallback posteriors (which use the uniform baseline prediction); report fallback counts and bag count. Maximum diagnostic wall time: 300s. Freeze scripts, engine sources, lexicon, M527 traces/panels, and the native extension before evaluation.

## Metric and gates

For each turn, compare predicted tile-type proportions for all 27 tile types (A-Z and blank) with the actual rack proportions using mean multiclass Brier score. The baseline prediction is the public unseen tile proportion. Primary diagnostic is posterior-minus-uniform Brier; negative favors posterior. Aggregate by seed/game first; report per-arm/per-phase values and a descriptive 95% paired-seed bootstrap interval (10,000 resamples, fixed RNG seed 5280001). Report number of eligible states, replay validation, posterior completion/fallback rate, runtime, and tiles-played/bag descriptors.

A **development signal** requires at least 80 eligible states across at least 16 complete game traces, a lower Brier score in at least 7/10 paired seeds, and mean relative Brier reduction >=5%. Failure rejects the present one-step softmax approximation as a useful tile-composition predictor on this cohort; it does not prove all inference or full-search value is absent. Passing only justifies a separately preregistered prospective calibration replication on untouched games. No move selection, panel strength calculation, parameter tuning, or default change is permitted from M528.

## External source

Richards & Amir, [Opponent Modeling in Scrabble](https://ijcai.org/proceedings/2007/239), IJCAI-07, pp. 1482-1486. Mechanism: infer possible opponent leaves from the observed move, weight by a model of move choice, then sample leaves to bias simulation. Their paper also distinguishes the full-knowledge ceiling from the approximate inference method. No source code is copied.

## Artifacts

- Runner: `mitsake/scripts/m528_macondo_rack_posterior_calibration.py`
- Frozen inputs: `M-528_implementation_freeze.json`
- Source traces/panels: M527 control/treatment JSON and JSONL.

## Retry 1 amendment (before rerun)

The first frozen run replayed the boards, scores, racks, and bag counts but is invalid for posterior calibration: bookkeeping checked `game.turn` after applying the search move, when the turn had already passed to Macondo, and therefore never saved the search-seat previous view. All 242 candidate rows fell back with `seat_changed`; the posterior was never updated. Preserve that artifact as an implementation failure, not a negative result.

Retry 1 changes only the replay bookkeeping to associate the pre-move view with the actor recorded in that row. It uses the same M527 traces, posterior settings, metric, thresholds, and bootstrap seed. The corrected script is `mitsake/scripts/m528_macondo_rack_posterior_calibration_retry1.py`; outputs use the `M-528_retry1_` prefix. No outcomes or per-state calibration values were inspected before this correction and new freeze.
