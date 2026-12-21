# M1145: retrospective actual-rack bingo blocking diagnostic

Status: registered before extracting the M1126 depth-2 loss/control counterfactuals. This is a descriptive mechanism screen, not a strength test.

## Question

When Quackle immediately played a bingo after Mitsake, did Mitsake's preceding public-view move leave that bingo opportunity open even though a near-score legal alternative would have removed every seven-tile play from Quackle's subsequently revealed rack?

## Cohort and protocol

Use all 80 M1126 depth-2 seat-swapped games and their audited actor-only traces. Pair adjacent completed turns only through the trace's start/complete records. Analyze each Mitsake play whose immediate following Quackle play used seven tiles. Reconstruct Mitsake's decision from its recorded public view and verify the recorded action against generated legal plays. Use Quackle's rack only from its own next `decision_start`, as retrospective diagnostic information; it is never an input to Mitsake move selection.

For each context, enumerate legal Mitsake plays scoring at least the recorded play's immediate score minus five points. Apply each alternative to a copy of the board, then directly revalidate Quackle's exact observed bingo placements against that board and its actual next-turn rack. A counterfactual blocks the observed bingo if those placements cease to be legal. Keep the recorded action as an integrity control. This tests the observed bingo lane, not whether every possible bingo is blocked. Do not model the changed draw, later play, game outcome, or counterfactual win probability.

Report evaluated contexts and mismatches, blocker frequency overall and by retrospective game result, minimum score cost, and cluster-level rates. The outcome split is descriptive and confounded. Do not use thresholds from this diagnostic to claim a policy gain or change engine code/defaults. A concentrated signal would motivate a new prospective public-information screen with sampled opponent racks and common draws.

## Integrity and limits

Require all recorded Mitsake actions to match a generated legal action, the actual Quackle bingo to be legal on the resulting board/rack, and the unchanged Mitsake action to preserve that bingo. Record runtime and source/lexicon identity. No match seeds, new games, external calls, or champion changes.
