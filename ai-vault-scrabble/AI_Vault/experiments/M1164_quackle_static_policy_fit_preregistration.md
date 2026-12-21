# M1164 preregistration: does Quackle's observed play match a static policy?

**Route:** retrospective exact-rack policy diagnostic; no policy or strength inference.

## Motivation

Richards and Amir's IJCAI 2007 opponent-rack model assigns likelihood to a hidden rack when the observed opponent play is the highest-ranked static play under score plus leave. M1163 found that Quackle's actual reply was maximum-score on only 32.9% of play turns, but maximum score is not the paper's score-plus-leave policy. This audit tests the specific policy assumption on Quackle's actual rack and board before considering a posterior implementation.

## Cohort and metrics

Use all M1126 depth-2 Quackle decision-complete plays with bag >=20 in the 80 replayed games. Reconstruct all legal plays from Quackle's recorded rack/board and verify the actual move is legal. Rank legal actions by `move score + KLV2 value of leave`, using deterministic ties by move score then existing `tie_key`. Also rank by immediate score as a comparator. Report actual move rank, top-1/top-5/top-23 inclusion, score-plus-leave gap from best static move, and max-score rate, overall and descriptively by bag phase and Mitsake game outcome. Bootstrap seed clusters.

## Integrity and limits

Quackle rack is used only to reconstruct Quackle's own legal-choice ranking retrospectively; it never enters a public move policy. This measures alignment with Mitsake's current KLV2, not Quackle's private evaluator or simulation policy. Outcome strata are confounded. No game is rerun; no match/official seeds or engine defaults change. Do not implement an argmax likelihood unless the calibration is strong and a separate prospective protocol is registered.
