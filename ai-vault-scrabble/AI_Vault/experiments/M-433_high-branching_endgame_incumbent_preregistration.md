# M-433 preregistration: fresh high-branching exact-endgame replication

## Question and basis

Does the M431 anytime root incumbent reduce exact continuation regret on fresh endgame positions where the root slate is large enough for bounded exact solving to time out? M432 found six eligible states in three training groups, all solved exactly in at most 413ms; its five validation games had no states within the six-tile threshold. M431's two regret-improving states had candidate slates of 22 and 24 actions. This motivates a preregistered public-state complexity stratum, not selection by result values.

## Frozen collection

Reserve seeds `20267265-20267269` for five training games and `20267270-20267284` for fifteen validation games. Clone the M432 M417-derived collector into an M433-specific collector with four fixed batches. Preserve Macondo v0.13.8, NWL23, M417 teacher settings, row/privacy validation, and Rust/Python candidate parity. Change only collection ID, batch table, output paths, and caps. No test split, strength panel, retries, or seed replacements. Cap each five-game batch at 3,600 seconds and the full run at 14,400 seconds. Freeze the collector/runtime before collection; if a batch fails or the total cap is reached, retire the full block.

## Frozen eligible cohort

Eligible rows are public decisions where `bag_count == 0`, own rack size plus opponent rack size is at most six, and the recorded legal candidate slate contains at least 16 actions. The slate threshold is fixed from the M431 timeout positions (22 and 24 actions) before collecting M433. Apply this filter using only those public-state descriptors; do not inspect move scores, selected actions, or continuation utilities when assigning the cohort. Include every qualifying row in training and validation. The primary confirmation set is validation, grouped by game seed; require at least five validation game groups with an eligible row, otherwise report feasibility failure and no treatment statistic.

## Comparison and criteria

For each eligible row, compare default-off baseline versus `exact_endgame_keep_completed_action=True` on the identical state, each using a 5,750ms solver budget and 6,000ms decision deadline. Alternate arm order by row index. Apply each returned action and solve its exact continuation from the actual side to move. Primary metric is validation game-macro mean treatment-minus-baseline exact regret; also report every game-group result, number of incomplete solves, differing actions, legality, and decision time.

Prediction: the validation game-macro regret change is below zero, at least three of five-or-more eligible validation groups improve, and every choice is legal and under 6,250ms. If all high-branching solves complete in both arms, the M431 timeout mechanism was not activated and the experiment is a no-signal result for this stratum. No tuning or repeated validation analysis. This remains move-regret evidence only, not a competitive strength claim or promotion result.

## Falsification and provenance

The generalization prediction fails if the eligible validation cohort is large enough but its macro mean is nonnegative, fewer than three groups improve, any choice is illegal, or any decision exceeds 6,250ms. A cohort below five eligible validation groups is a feasibility failure, not evidence against the algorithm. M431 and M432 artifacts document the lineage; no code is copied from Macondo or another external project.
