# M1421 closed: LEVEL5 action likelihood did not improve retained-rack prediction

M1420's opt-in rackout override failed its registered external-strength gate and remains off by default.

M1421's replay smoke passed on a separate cluster. On the frozen 24-cluster M1372 cohort, 384 preselected Macondo placement observations yielded 41 eligible transitions across 21 clusters (10.7%); this is below the preregistered 60-observation minimum. Replay integrity matched 586 SearchAgent public views and resolved 1,176 logged legal moves. The screen used 128 common physical proposals per observation, identical refill streams, and no outcomes or hidden racks as likelihood inputs.

Mean tile-presence Brier was 0.10438 for LEVEL5, 0.10064 for physical uniform, and 0.09875 for T=3. LEVEL5 Brier reduction was -0.00374 vs uniform (cluster 95% CI [-0.00979,+0.00193]) and -0.00563 vs T=3 ([-0.01096,-0.00077]). It therefore failed the accuracy gate and was worse than T=3. Mean count MAE was 0.22528 for LEVEL5, 0.22552 for T=3, and 0.23042 for uniform; this small secondary count result does not override the primary Brier failure. Median LEVEL5 ESS was 44.9/128.

The reported 62.7 ms p95 is per proposed-rack likelihood evaluation, not the preregistered full per-observation inference time; the registered cost unit was not measured by this instrumentation. No cost pass is claimed. Given the primary-score failure and insufficient eligible observations, the route closes without expanding the cohort, integrating the model, or making a strength claim. No official seeds were used.

Artifacts: `M1421_retained_rack_likelihood_preregistration.md`, `M1421_cycle_report.md`, `M1421_source_freeze_v2.json`, `M1421_smoke_v2.json`, `M1421_screen.json`, and `M1421_screen.md`.
