# M837 preregistration: lower-tail opponent-reply root support

**Date:** 2026-11-22. **Primary family:** root candidate generation and action support. **Stage:** local fresh-root value diagnostic; no competitive strength inference.

## Hypothesis and mechanism

The current root shortlist is ranked primarily by equity and immediate score. A move with middling average static ranking may be valuable because it avoids catastrophic opponent replies across uncertain racks. Add a fixed-width defensive reserve selected by the empirical lower-tail (10th percentile) of the existing depth-two value over a separate hidden-rack training set. This changes the support descriptor materially from M830's static Pareto objective; it does not change the evaluator, utility, search kernel, or risk preference at final move selection.

For each root, let `P24` be the first 24 unique legal actions under the exact Python `equity_score_union` ordering, after full legal-set generation. Let `P12` be its first 12. Evaluate every action in `P24` on 16 common training rack worlds using the frozen M736 depth-two evaluator and `max_score` opponent replies. Define tail value as the empirical mean of the worst two of those 16 values (lower-tail CVaR at alpha 0.125; no interpolation). Treatment support is `P12` plus the four actions in `P24 \ P12` with the highest tail value, ties by existing equity-score ordering. Control support is the first 16 actions in `P24`.

## Preregistered cohort and worlds

- Generate fresh NWL23-local `RandomAgent(mode="plays")` games, seeds 8370101-8370200 in order, using a frozen source/runtime/lexicon snapshot. No Macondo helper or opponent match.
- Capture the first decision satisfying: own rack size 7, opponent rack positive, bag 1-20, and 24-99 unique legal plays. Require exactly six distinct-game roots; if the 100-seed frame cannot fill six, stop as feasibility failure and evaluate no roots.
- Generate 16 risk-estimation worlds, 32 independent selection worlds, and 96 independent held-out worlds per root. All are uniform without-replacement opponent racks from the same public unseen multiset. Use disjoint streams and common worlds across all actions/arms within each role. Freeze world IDs before values.
- Each support contains exactly 16 unique legal actions. Choose the arm's move by highest mean depth-two value on the 32 selection worlds. On the 96 holdout worlds, evaluate every action in the union of both supports and all 24 pool actions to obtain independent action values and the per-root best-in-P24 reference. No post-hoc support or metric changes.

## Primary metric and gates

Primary diagnostic: paired held-out value of treatment-selected minus control-selected move, equally averaged across six roots; also report per-root signs, treatment/control regret against the held-out best P24 action, support overlap, tail/support computation cost, total native value calls, and all integrity telemetry.

Directional advancement requires mean paired value delta >= +1.0 evaluator point/root and treatment wins >=4/6 roots. Hard safeguards: all six roots complete; exactly 16 unique legal actions/arm; Python/native root support parity; exact tile invariants and unchanged public views; all values finite; disjoint risk/selection/holdout worlds; no fallback or truncation; and total runtime <=900s with <=150s/root. A failure or timeout ends this cohort; no partial pooling, replacements, or retries.

This is a six-root mechanism screen, not a confidence-based strength result. A pass only justifies an independent held-out local replication or separately authorized competition test; it does not change production defaults or champion.

## Falsification and interpretation

The mechanism is rejected for this tested regime if the directional gate fails, if tail-selected additions do not enter the treatment support as specified, or if held-out regret is not better despite a positive mean difference. If support integrity or resource gates fail, the hypothesis is untested. A positive result can reflect the fixed depth-two evaluator and RandomAgent-like reachable root distribution; it does not demonstrate advantage against Macondo.

## Inputs and safeguards

Use the local NWL23 lexicon only. No Macondo calls, no official competitive seed ledger, no cloud processing, and no prior M819/M821/M830 root or value reuse. Preserve all unrelated dirty work. Keep champion/defaults and benchmark definitions unchanged. Freeze implementation, runtime, candidate identities, position cohort, worlds, analysis, and thresholds before evaluating any native values.
