# M571 preregistration: equity/score union preserves reply support

**Date:** 2026-11-13. **Class:** fresh policy-support diagnostic; no strength comparison.

## Hypothesis

M570 found that top-K equity replies omit many Macondo actions. A structurally different candidate is a reply pool formed from the union of the top four static-equity plays and top four immediate-score plays. Reusing the established equity-score union principle may retain high-equity replies while recovering high-score actions omitted by equity-only truncation.

## Frozen cohort

- Collect 40 fresh NWL23 games, seeds 20269938-20269977, against pinned Macondo v0.13.9 SIMMING_BOT at a fixed 12-second context.
- Keep EX-182 Mitsake settings, one thread, pinned helper/data/lexicon, and post-choice Macondo-rack telemetry. No retries/replacements; stop at first Macondo panic or 3,600 seconds.
- Replay and validate all legal actions from the true pre-choice Macondo rack, while ensuring the rack is never exposed to Mitsake.
- Analyze every valid Macondo play, excluding exchanges and separating terminal playout settlements. Require at least 30 complete games and at least 400 valid plays; otherwise no metric.

## Frozen candidate and metric

Reference action probabilities are the all-legal static-equity softmax at T4. Compare two truncated reply supports:

- Control: top four moves by static equity.
- Treatment: union of top four static-equity moves and top four immediate-score moves (deduplicated).

Primary: per-game action-coverage difference (union minus equity-only), where coverage means the actual Macondo move belongs to the candidate support. Compute the mean across games and a 20,000-replicate game-cluster bootstrap 95% CI (seed 571). Support the union mechanism only if the lower interval bound exceeds +0.05. Falsify material coverage gain if the upper bound is <=0; otherwise inconclusive.

Also report reference T4 probability mass captured and conditional expected static equity/score under each support as descriptive tail-value diagnostics. No model fitting, K search, strength inference, or default change. A positive coverage result would motivate a separate runtime and equal-compute playing-strength test.
