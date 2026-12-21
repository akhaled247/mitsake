# M1149: were M1126 losses already lost at endgame entry?

Status: registered before extracting score/bag trajectories. Retrospective descriptive diagnostic only.

## Question

Among the 36 M1126 depth-2 Mitsake losses, how often was Mitsake already tied or behind when its first turn began with seven or fewer tiles in the bag, versus entering that phase ahead and then losing? This distinguishes midgame deficit generation from late lead conversion as the next subsystem to investigate.

## Cohort and measurement

Use all 80 audited M1126 depth-2 seat-swapped games. For each game, find Mitsake's first `decision_start` public view at bag <=14 and <=7. Compute lead from Mitsake's perspective using the public score vector and actor seat. Record terminal spread, outcome, and whether the game reached each view. Outcomes are joined only after the public score/bag trajectory is extracted. Report losses, wins and cluster-level W/D/L; no exact rack or opponent private action is used beyond audited trace ordering.

## Interpretation rule

If at least 25% of losses reach Mitsake's first bag<=7 decision with a positive lead, prioritize late lead conversion/endgame play for the next diagnosis. If fewer than 25% do, prioritize earlier-phase scoring and rack development. Report the cluster-bootstrap 95% interval for the loss fraction with positive late-entry lead (10,000 replicates; seed 1149). This is a routing heuristic only, not a causal or strength claim. No source/default changes or match seeds.

## Integrity

Require a terminal audited game summary and complete decision-start/complete trace pairing. Check actor identity, score vector, seat, bag count and summary spread. Preserve one row per game, source hashes and the full aggregate.
