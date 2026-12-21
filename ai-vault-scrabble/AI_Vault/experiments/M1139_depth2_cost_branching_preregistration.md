# M1139 depth-2 costly-decision branching diagnostic

Status: preregistered before processing the full frozen trace cohort. Descriptive diagnostic only; no outcomes, source changes, games, or official seeds.

## Question

M1126 depth-2 used substantially more charged wall than control, and costly decisions are a priority. Test whether legal root branching size explains the observed wall-time tail, which would distinguish root-evaluation pressure from other position features before implementation work.

## Frozen cohort and measurements

Use all Mitsake decision starts/completions in the M1126 depth-2 game0 trace for clusters 1-40. Selection is every decision, independent of final result. Regenerate legal plays from each actor-visible public start view with local NWL23. For play actions, assert the recorded move is legal and record legal play count, wall_ms, board tile count, bag count, and phase. Record pass/exchange separately; exclude those from the primary play regression. Missing, invalid, or negative wall values are integrity failures; do not drop them silently.

Primary descriptive metric: Spearman correlation between `log1p(legal_play_count)` and `log1p(wall_ms)` over legal play decisions. Also report wall-time and root-count medians by phase, top wall decile vs remainder, and per-cluster correlation. Use cluster bootstrap over the 40 seed clusters for a 95% interval. Record total charged wall and cohort counts.

A branching-led tail is supported only if the primary correlation is >=0.50, its cluster-bootstrap lower bound >0, and top-decile wall decisions have >=2x median legal-root count versus the remainder. Otherwise do not pursue a root-cardinality-only optimization from this diagnostic. Either outcome is descriptive and cannot establish a strength gain.

## Integrity

Verify every trace pair and public start/completion alignment; no outcome fields may be used in selection or analysis. Verify recorded plays against regenerated legal actions, conserve public tile inventory, and include all decisions in the report. Runtime uses historical per-turn wall_ms; no fresh timing benchmark is run.
