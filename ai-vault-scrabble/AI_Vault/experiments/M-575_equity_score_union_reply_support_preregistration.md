# M575 preregistration: fresh equity/score union reply-support replication

**Date:** 2026-11-13. **Class:** opponent-policy support diagnostic; no playing-strength comparison.

## Hypothesis

M570 development traces showed that the four highest static-equity moves captured only 44.9% of Macondo v0.13.9 SIMMING_BOT's observed plays. A reply support formed by the deduplicated union of the top four static-equity plays and top four immediate-score plays may recover a material portion of choices omitted by equity-only top four. M571 could not test this because Macondo panicked before its 30-game/400-play minimum. M575 tests the same structural hypothesis on an independent, newly specified cohort with the M574-validated collection clocks.

Prediction: the game-equal action-coverage gain (union minus equity-top4) is positive, with a 20,000-replicate game-cluster bootstrap lower 95% bound above +0.05. Falsification of a material gain: upper bound <=0. Otherwise inconclusive.

## Frozen cohort and clocks

- Collect 40 fresh NWL23 games on seeds 20269998-20270037 against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Macondo helper: `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, one thread, deterministic helper master seed, `MACONDO_CGP_BOT_TIMEOUT_SIM=24` (24-second request/process cap).
- Mitsake: EX-182 structural settings, Rust depth 2, 12 candidates, eight trials, 1,200 ms rollout/total decision budget, 300 ms decision reserve, native/trie warmup, equity-score-union candidate pool, max-score reply, legacy utility, exact threshold six, and keep-completed-action enabled.
- Capture actual Macondo rack only after its action. Rack is never made available to Mitsake. Preserve full panel and turn stream.
- No retries, replacements, or pooling with M569, M571, M573, or M574. Stop on first helper/panic/truncation, any Mitsake decision over 1,200 ms, or 3,600 seconds. Require 40/40 terminal games, zero failures/overruns/truncations, >=400 valid Macondo plays, exact legal-move/score replay, rack conservation, and 40/40 frozen implementation hashes before computing the primary metric. Otherwise report feasibility/integrity failure and no action-support result.

## Frozen measurement

For each legal Macondo play, reconstruct every legal move from the true pre-choice board and rack, excluding exchanges and separating terminal playout settlements. Reference weights are the all-legal static-equity softmax at temperature 4. Control support is the top four by static equity. Treatment support is the deduplicated union of top four by static equity and top four by immediate score.

Primary: per-game action-coverage difference, treatment minus control, averaged equally over games. Bootstrap 20,000 times by resampling games with replacement, PRNG seed 575. Advance the support hypothesis only if the lower 95% bound exceeds +0.05; falsify a material gain if the upper bound is <=0; otherwise inconclusive. Also report reference softmax mass captured and conditional expected equity/score as descriptive diagnostics.

## Limits and interpretation

This measures support of one pinned Macondo action policy at the stated 24-second cap. It does not show that a supported move is strategically optimal or that adding it improves playing strength. M575 uses 300 ms Mitsake reserve and a 24-second Macondo cap; its measurements cannot be pooled with M569's 12-second/no-reserve cohort or used as an EX-182 strength result. A positive result only motivates a separately preregistered equal-compute strength experiment for a tail-preserving response sampler. No production defaults, champion, or promotion gates change.

## Reproduction

The implementation freeze records exact panel command, environment, source/data/helper hashes, and seed range. Freeze the analyzer and its dependencies before starting collection. After collection, hash the validated turn stream into the analysis freeze before running analysis. Analyzer: `mitsake/scripts/m575_equity_score_union_reply_support.py`.
