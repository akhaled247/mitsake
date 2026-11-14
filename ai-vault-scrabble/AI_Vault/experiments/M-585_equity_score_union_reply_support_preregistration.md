# M585 preregistration: fresh equity/score union reply-support replication

**Date:** 2026-11-13. **Class:** opponent-policy support diagnostic; no playing-strength comparison.

## Hypothesis

The M575 hypothesis remains untested because its 40-game collection failed the strict clock gate. M570 development traces found that equity top four captured 44.9% of Macondo v0.13.9 SIMMING_BOT actions. The deduplicated union of top four static-equity moves and top four immediate-score moves may recover choices omitted by equity-only top four.

Prediction: the game-equal action-coverage gain (union minus equity-top4) is positive, with a 20,000-replicate game-cluster bootstrap lower 95% bound above +0.05. Falsify material gain if the upper bound is <=0; otherwise classify as inconclusive.

## Frozen cohort and clocks

- Collect 40 fresh NWL23 games on seeds 20270048–20270087 against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Macondo helper `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, one thread, deterministic helper master seed, and `MACONDO_CGP_BOT_TIMEOUT_SIM=24`.
- Mitsake uses EX-182 search settings: Rust depth 2, 12 candidates, eight trials, 1,200 ms rollout and total decision budgets, **400 ms decision reserve**, native/trie warmup, equity-score-union candidate pool, max-score reply, legacy utility, exact threshold six, and keep-completed-action enabled. Cooperative movegen stays disabled.
- Capture Macondo's actual rack only after its action; never expose it to Mitsake. Preserve full panel and turn stream.
- No retries, replacements, or pooling with M569, M571, M575, or M584. Stop on the first helper/panic/truncation, any Mitsake decision over 1,200 ms, or 3,600 seconds. Require 40/40 terminal games, zero failures/overruns/truncations, at least 400 valid Macondo plays, exact legal-move/score replay, rack conservation, and all frozen implementation hashes before computing the primary metric. Otherwise report integrity failure only.

## Frozen measurement

For each legal Macondo play, reconstruct every legal move from the true pre-choice board and rack, excluding exchanges and separating terminal settlements. Reference weights are the all-legal static-equity softmax at temperature 4. Control support is the top four by static equity. Treatment support is the deduplicated union of top four by static equity and top four by immediate score.

Primary: per-game action-coverage difference, treatment minus control, averaged equally over games. Bootstrap 20,000 times by resampling games with replacement, PRNG seed 585. Advance only if the lower 95% bound exceeds +0.05; falsify material gain if the upper bound is <=0; otherwise inconclusive. Report reference softmax mass captured and conditional expected equity/score as descriptive diagnostics.

## Limits

This measures support of one pinned Macondo policy at the stated clocks. It does not show that supported moves are strategically optimal or that adding them improves playing strength. If the support gate passes, separately preregister an equal-compute strength experiment. No production defaults, champion, or promotion gates change.

## Reproduction and analysis gate

Freeze the exact panel command, source/data/helper hashes, and the M585-specific analyzer `mitsake/scripts/m585_equity_score_union_reply_support.py` before collection. It is a label/path/seed adaptation of the frozen M575 analyzer; the move reconstruction, legal replay checks, estimand, resampling unit, bootstrap count, threshold, and candidate definitions remain identical. After integrity and exact replay pass, hash the validated turn stream into the analysis freeze before running it. Keep timing and integrity checks separate from support metrics.
