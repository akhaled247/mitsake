# M733 interpretation amendment 01: candidate-0 identity and scope

**Recorded:** 2026-11-19, after the frozen analysis was opened. This amendment clarifies interpretation only. It does not modify frozen code, data, primary metric, threshold, or analysis.

## Candidate-0 identity

In the frozen M733 implementation, candidate 0 is the first move in the native `equity_score_union` top-12 ordering. It is the static-equity-ranked control. It is **not** the action selected by Mitsake's current `SearchAgent` champion policy. The preregistration's isolated phrase ?current-policy control? was ambiguous; the elsewhere-explicit phrase ?top-equity action? and frozen implementation determine the actual tested comparator. No actual champion choice was recorded or evaluated.

## Result interpretation

The registered positive result supports this narrow statement: within the first 12 native-ranked actions, and under the fixed depth-2 stochastic evaluator, pilot disagreement mining enriched a fresh local cohort for roots with higher independent holdout regret of the static top-equity action than disjoint random controls. It does not establish regret of the champion-selected action, full legal-action support, a game-theoretic oracle, improved move selection, or competitive playing strength.

The frozen primary result remains unchanged: mined mean regret 1.91136, random mean 0.11495, difference +1.79641 spread points/root, frozen root-bootstrap 95% interval [+0.78885,+3.00490]. The preregistered diagnostic enrichment gate passed. The independently replayed analyzer reproduced this interval exactly; a secondary bootstrap with sorted root-key order yielded [+0.77751,+2.99397], retaining the same decision.

## Post hoc distribution limitations

Exploratory descriptors show every scored root had bag count 11-20. Mined roots averaged 449.85 legal plays versus 281.40 for random controls. Thus the result may reflect, in part, branching-factor or cohort selection differences. These descriptors were computed after the primary result and are not confirmatory, are not thresholds, and must not be used to retune M733. A fresh, preregistered, branching-matched study is needed to test whether pilot disagreement adds enrichment beyond legal-move count and game phase.
