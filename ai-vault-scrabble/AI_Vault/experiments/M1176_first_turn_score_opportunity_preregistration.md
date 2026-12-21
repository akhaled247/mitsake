# M1176: first-turn immediate-score opportunity cost

Status: retrospective descriptive diagnostic; registered before scoring the frozen first-turn actions.

## Question

In the same M1126 games, does Mitsake's first move leave a material legal immediate-score opportunity unused? This separates first-rack luck from one directly controllable part of opening policy.

## Cohort and measure

Use the first Mitsake decision in each of the 160 M1126 games (80 per arm, 40 clusters per arm). Reconstruct all legal plays from the public start board/rack and local NWL23. Match the recorded chosen play by its exact placement set; record chosen score, maximum legal score, regret (maximum minus chosen), whether the chosen score ties the maximum, and whether any legal play exists. If no play is legal, the maximum score and regret are zero and a pass/exchange cannot count as a max-score play. Compute these public-action measures before joining final game outcomes.

Report by arm and final outcome. Bootstrap the win-minus-loss differences in mean score regret and maximum-score selection rate by M1126 seed cluster, 10,000 resamples, seed 1176. Also report median regret and counts. This is an outcome-conditioned descriptive diagnostic, not a causal or strength estimate. No games, new seeds, engine modifications, or champion changes.
