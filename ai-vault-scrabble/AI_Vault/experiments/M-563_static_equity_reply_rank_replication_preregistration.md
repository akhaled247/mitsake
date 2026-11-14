# M563 preregistration: reply-rank replication with a 12-second Macondo context

**Date:** 2026-11-13. **Class:** fresh-cohort opponent-policy diagnostic; not a strength panel.

## Rationale and hypothesis

M561 supported material immediate-score mismatch against Macondo SIMMING_BOT at a six-second context. Its secondary static-equity rank descriptor suggested that the bot often accepts lower score for a strong leave. M562 was infeasible: the same Macondo build panicked after six complete games at its six-second context. No M562 rank metric was computed. M563 repeats the preregistered rank comparison with a fixed 12-second Macondo action context to reduce deadline failures. It is a separate budgeted opponent cohort and will not be pooled with M561 or M562.

Hypothesis and primary measure remain as M562: Macondo's selected play ranks higher under Mitsake static equity than under immediate score. Support requires the lower 95% game-cluster interval for the mean within-turn rank difference to exceed +0.05. Falsification requires the upper bound to be <=0; otherwise report inconclusive.

## Frozen collection

- Collect 20 fresh NWL23 games, seeds 20269778-20269797, against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Mitsake uses frozen EX-182 settings: Rust, depth 2, 1200ms rollout cap, 12 candidates, 8 trials, `equity_score_union`, `max_score` reply evaluation, legacy rollout utility.
- Macondo context is 12 seconds, one thread, pinned helper/data/lexicon, with the M561/M562 deterministic master-seed policy. Record true Macondo rack only in post-choice telemetry. No retries or replacement seeds; stop at the first Macondo panic or 3,600-second cap.
- Analyze only complete games in the contiguous seed prefix. Minimum feasibility is 15 complete games and 200 uniquely reconstructed legal Macondo plays.

## Measurement and integrity

Use the M562 rank analyzer and transition-replay logic unchanged, with only the registered seed range, file paths, experiment id, and freeze hashes updated. For each play, use the tie-inclusive percentile of the applied legal move among the true-rack legal plays under immediate score and Mitsake static equity; subtract score rank from equity rank. Average within game, then equally across game clusters. Use 20,000 game-cluster bootstrap replicates, seed 563. Exchanges are excluded from the primary but included in integrity totals. Report score regret only descriptively.

Require unique board-delta/rack replay, terminal playout settlement separation, valid exchanges, draw transitions, 100-tile conservation, no rack leakage, and all pre-run hashes matching. Any unexplained transition or version mismatch invalidates the cohort. If the minimum is not met, record feasibility failure and compute no rank metrics.

This tests action-policy calibration at a declared 12-second Macondo budget. It makes no claim about six-second behavior, game strength, production policy, or promotion. A positive result only justifies a subsequent frozen reply-model comparison on independent states and, if promising, an EX-182 strength evaluation.
