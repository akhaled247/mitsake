# M1260: retrospective M1253 loss-turn reference audit

Date: 2026-12-21

## Purpose and limits

M1253 was an audited 80-game panel and is closed. This post-match forensic audit asks whether sampled SearchAgent actions from wins and losses differ in hindsight value against an independent depth-2 reference. Outcomes are used only to stratify the retrospective sample. This is descriptive selection-conditioned evidence: it cannot identify causal move regret, change strength claims, promote a default, or reuse M1253 as a confirmation set.

## Frozen sample

- Source: audited `M1253_turns.jsonl` and `M1253_panel.json`; verify file SHA-256 values before recording them.
- Use SearchAgent actor turns only, linked by `game_index`; label game win/loss from `spread_search` in the audited panel summary.
- Bag phases: early >=45, middle 20-44, late <20.
- For each of the six outcome-by-phase strata (win/loss x early/middle/late), sample four distinct games uniformly with seed `126003021`, then sample one SearchAgent turn uniformly within the selected game's stratum using the same RNG. If a stratum has fewer than four eligible games, stop with no adaptive replacement.
- Total planned: 24 public positions, four per stratum. Do not inspect unsampled move details before this selection is frozen in the output.

## Evaluation

- Reconstruct only the actor's public view from the turn telemetry.
- Form the 12-root `equity_score_union` legal candidate pool. Include the actual played action if it is outside that pool and record the omission.
- Generate 64 common opponent-rack reference worlds per position from public unseen tiles with seed `126003121` and evaluate each root/action using native depth-2 legacy values. The first 32 worlds select the best candidate root; the final 32 estimate its paired value difference over the action actually played.
- Primary descriptive metric: selected-candidate minus played-action reference value on the held-out 32 worlds, separately for sampled win and loss positions and overall. Use 20,000 stratified position/world bootstrap resamples with seed `126003221`. Keep the six strata equally weighted.
- Record all 24 selected positions, legal root IDs, actual action inclusion, values, trace/panel hashes, and wall/CPU time.

Any apparent loss-specific regret is a hypothesis for a new outcome-blind development cohort, not a result to fit on M1253. There is no pass/fail or strength gate in this retrospective audit. Do not run games or modify engine defaults.
