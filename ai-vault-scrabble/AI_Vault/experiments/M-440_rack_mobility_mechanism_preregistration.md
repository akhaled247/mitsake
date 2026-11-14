# M440: Rack-mobility proxy mechanism and cost diagnostic

## Hypothesis

The weak M439 frontier result suggests board geometry alone is an incomplete proxy for candidate-slate width. The next hypothesis is that the exact legal-move count available from the leave rack on the post-move board predicts the acting side's next-turn slate better than frontier change or static equity.

This is a deterministic mechanism diagnostic on constructed legal-board fixtures. It is not a game, source-rate, M431, or strength experiment.

## Frozen procedure

- Construct six deterministic public fixtures from sequential legal plays in NWL23, using three board shapes and two fixed racks per shape. Do not use game seeds or prior experiment traces.
- For each fixture, generate the frozen equity/score-union candidate slate using 12 candidates per component.
- For every candidate play, apply its placements to a board copy and compute (a) leave mobility: number of legal plays from the leftover rack on that board before drawing; and (b) next-turn slate: number of legal plays after adding the same fixed, ordered draw prefix up to rack size seven. This models the opponent passing and isolates the rack/board effect under common draws.
- Compare leave-mobility ranks with next-turn slate counts using pooled Spearman correlation. For each fixture, compare the actual next-turn slate of the move selected by leave mobility with the score-greedy and static-equity choices.
- Record aggregate counts, per-fixture slate summaries, Spearman correlation, and runtime only. Do not save move identities, words, scores, or candidate values.

## Decision rule and limits

Mechanism screen passes if pooled Spearman rho is at least 0.20 and the mobility-selected move yields a strictly wider next-turn slate than score-greedy on at least four of six fixtures. Report static-equity comparisons descriptively. Also report mobility-evaluation wall time and candidate movegen count; any source-policy pilot must account for this added cost.

Failure rejects this proxy in the tested formulation and motivates a different source mechanism. Passing only licenses a preregistered fresh source-feasibility pilot. The fixtures are synthetic and small; no population, natural-game, or strength inference is permitted.
