# M588 preregistration: immediate-score support breadth

**Date:** 2026-11-13. **Class:** fresh-cohort opponent-policy support diagnostic; no playing-strength comparison.

## Hypothesis

M587 found that equity top four plus score top four increased Macondo action coverage over equity top four by +4.98 percentage points, with a game-cluster 95% interval [+2.90,+7.28] points. Its preregistered minimum-material gate was inconclusive. The next question is whether expanding the immediate-score component from four to eight moves adds useful coverage while keeping the deduplicated support set within Mitsake's 12-candidate ceiling.

Prediction: E4+S8 exceeds E4+S4 by at least 2 percentage points in game-equal action coverage; require the 20,000-replicate game-cluster bootstrap lower 95% bound >+0.02. Falsify a positive increment if the upper bound <=0; otherwise inconclusive. The +0.02 threshold is a prospective practical threshold for the four extra support slots, chosen before collecting M588 data.

## Frozen cohort and configuration

- Forty fresh NWL23 games on seeds 20270138–20270177 against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Use the M586/M587 opt-in timing configuration: cgo-1p2 helper, one thread, deterministic master seed, 24-second helper cap, 400 ms Mitsake reserve, 1,200 ms total/rollout cap, cooperative movegen deadline enabled, and M583 complete-root fallback active only through that option. Keep all other EX-182 panel settings unchanged.
- Preserve post-choice Macondo rack telemetry, never expose the rack to Mitsake, and retain panel/turn streams.
- No retries/replacements or pooling with earlier cohorts. Stop on any helper/panic/truncation, Mitsake decision over 1,200 ms, or 3,600 seconds. Require 40/40 terminal games, zero timing/helper/truncation failures, >=400 valid Macondo plays, exact move/score replay, rack conservation, seed coverage, and all frozen hashes before analysis.

## Frozen measurement

For every legal Macondo play, reconstruct all legal moves from the true pre-choice board/rack, excluding exchanges and separating terminal settlements. The base support is E4 union S4; the wider support is E4 union S8, deduplicated and capped at 12. Reference weights are the all-legal static-equity softmax at temperature 4.

Primary: the mean, equally weighted over games, of action coverage under E4+S8 minus E4+S4. Bootstrap 20,000 times by resampling games with replacement, PRNG seed 588. Advance the breadth hypothesis only if the lower 95% bound exceeds +0.02; falsify a positive increment if the upper bound is <=0; otherwise inconclusive. Report support mass, conditional expected equity/score, and support-set size as descriptive diagnostics.

## Interpretation limits

This measures coverage of one pinned Macondo policy on the observed game distribution. It does not establish strategic move quality or playing strength. M588 is discovery evidence for candidate breadth only. A positive result requires a separately preregistered equal-compute strategy test before any engine-strength claim. No defaults, champion, or promotion gates change.

## Reproduction

Freeze the panel inputs and M588-specific analyzer `mitsake/scripts/m588_score_support_breadth.py` before collection. The analyzer retains M587's legal-move, score, rack-conservation, seed, replay, and stream-hash checks; only the registered support definitions, primary contrast, threshold, seed range, and output identity change. Run the analyzer only after every panel gate passes.
