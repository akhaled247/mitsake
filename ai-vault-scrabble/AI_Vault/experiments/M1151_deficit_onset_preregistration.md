# M1151: when do M1126 losses fall behind?

Status: registered before extracting phase lead trajectories. Retrospective descriptive diagnostic.

## Cohort and measurement

Use all 80 audited M1126 depth-2 games. At every Mitsake `decision_start`, compute lead as actor-relative `scores[0] - scores[1]` and record bag count. Outcome is joined only after trajectories are frozen. For each game report the first decision lead in early (bag>=45), middle (20-44), late (8-19), and endgame (<=7) phases. For losses, identify the first observed transition from a positive lead to a nonpositive lead, or report never-ahead / no crossing. Do not use opponent private racks.

## Routing rule

If at least half of losses first become nonpositive by the first middle-phase decision (bag<=44), or never have a positive lead, prioritize early/midgame rack development and scoring. Otherwise investigate late-phase decisions. Report phase means, medians, counts, and 40-cluster bootstrap intervals for loss-phase mean leads (10,000 replicates; seed 1151). This is a diagnostic routing threshold, not causal attribution or a strength claim.

## Integrity

Require paired traces and audited terminal summaries; verify actor-relative score order, score/bag continuity, one row per game, and local source hashes. Preserve outcomes and the full trajectory. No engine source/default/seed changes.
