# M587 preregistration: action-support replication with cooperative deadline

**Date:** 2026-11-13. **Class:** Macondo opponent-policy support diagnostic; no playing-strength comparison.

## Hypothesis

The M575/M585 equity-versus-score-union support hypothesis remains untested because those cohorts failed strict timing integrity before analysis. The union of four highest static-equity and four highest immediate-score moves may capture materially more of Macondo v0.13.9 SIMMING_BOT's chosen actions than equity top four alone. M586 found a feasible ten-game clock configuration with 400 ms reserve and cooperative movegen enabled; it observed 88 cooperative interruptions and no overrun in 126 Mitsake decisions.

Prediction: game-equal action-coverage gain (union minus equity top four) is positive, with 20,000-replicate game-cluster bootstrap lower 95% bound above +0.05. Falsify material gain if upper bound <=0; otherwise classify as inconclusive.

## Frozen cohort and clocks

- Forty fresh NWL23 games on seeds 20270098–20270137 against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Use cgo-1p2 helper, one thread, deterministic master seed, 24-second helper cap, and EX-182 panel settings.
- Mitsake uses depth 2, 12 candidates, eight trials, 1,200 ms total/rollout cap, 400 ms decision reserve, warmup, equity-score-union candidate pool, max-score reply, legacy utility, exact threshold six, keep-completed-action, **cooperative movegen deadline enabled**, and its M583 complete-root fallback.
- Capture Macondo's actual rack only after its action; never expose it to Mitsake. Preserve panel and turn stream.
- No retries/replacements or pooling with M569/M571/M575/M585/M586. Stop on the first helper/panic/truncation, any Mitsake decision over 1,200 ms, or 3,600 seconds. Require 40/40 terminal games, zero failures/overruns/truncations, >=400 valid Macondo plays, exact legal-move/score replay, rack conservation, and all frozen hashes before computing support metrics. Otherwise integrity/timing only.

## Frozen measurement

For each legal Macondo play, reconstruct all legal moves from the true pre-choice board and rack, excluding exchanges and separating terminal playout settlements. Reference weights are all-legal static-equity softmax at temperature 4. Control support is static-equity top four; treatment support is their deduplicated union with immediate-score top four.

Primary: mean per-game action-coverage difference, treatment minus control. Bootstrap 20,000 times by resampling games with replacement, PRNG seed 587. Advance only if lower 95% bound >+0.05; falsify material gain if upper bound <=0; otherwise inconclusive. Report reference softmax mass and conditional expected equity/score as descriptive metrics.

## Interpretation limits

This tests support of one pinned Macondo policy under the M586 opt-in clock configuration. It does not show that supported moves are strategically optimal or improve playing strength. Cooperative movegen previously reduced completed work; M587 does not evaluate that tradeoff strategically. A positive result only motivates a separately preregistered equal-compute strength experiment. No production defaults, champion, or promotion gate changes.

## Reproduction and analysis gate

Freeze the exact panel command/source/helper/data hashes and M587-specific analyzer before collection. The analyzer is a label/path/seed adaptation of `m585_equity_score_union_reply_support.py`; move reconstruction, legal replay checks, estimand, resampling unit, bootstrap count, thresholds, and support definitions remain unchanged. After panel integrity passes, bind the turn-stream hash in the analysis freeze; the analyzer must complete every legal/rack/replay check before emitting metrics. Do not run it if any timing or collection integrity gate fails.
