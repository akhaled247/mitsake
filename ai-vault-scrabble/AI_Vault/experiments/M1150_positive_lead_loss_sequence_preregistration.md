# M1150: how did positive late-entry leads turn into losses?

Status: registered before inspecting post-entry action sequences. Retrospective diagnostic only.

## Cohort

Use exactly the 20 M1126 depth-2 loss games frozen by M1149 as having a positive Mitsake lead at its first decision start with bag <=7. Freeze trace names and M1149 entry lead/spread before reading post-entry move outcomes.

## Measurements

From the first qualifying Mitsake decision onward, pair every decision start/complete record. Record each actor's move score, seven-tile bingos, bag count, and game-over flag. Reconstruct score lead from the public score vector at each start. Identify the first observed lead crossing from positive to nonpositive and the preceding completed action. Compare the lead after the last recorded action with terminal spread to measure the residual terminal adjustment.

Classify each loss descriptively as first crossover on a Quackle bingo, first crossover on another Quackle scoring action, no recorded crossover before terminal adjustment, or another path. Report counts and score trajectories. Do not infer that a different root would have prevented the loss or that late exact search is at fault.

## Interpretation

If >=5/20 first crossovers occur on Quackle bingos after entry, next investigate public-information pre-endgame bingo defense. If >=5/20 have terminal adjustments of at least 20 points in the losing direction, inspect exact rack-out/endgame handling. Otherwise examine ordinary late scoring and lead management. This is a routing rule only; no source/default change or strength claim.

## Integrity

Verify exact cohort hashes, actor pairing, score continuity, final terminal game summaries, and no hidden-state reads. Preserve per-game rows, source hashes and runtime. No games or official seeds.
