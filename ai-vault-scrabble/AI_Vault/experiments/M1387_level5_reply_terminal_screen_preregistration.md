# M1387 preregistration — Macondo-calibrated reply policy terminal screen

## Question and hypothesis

Does changing only the sampled opponent reply model from `max_score` to the already implemented `level5_mix` make better root decisions on actual Macondo public views? M1386 supports the reply-policy prediction mechanism (held-out reduction 1.69 nats/action, cluster-bootstrap 95% CI [+1.39,+1.99]); it is not strength evidence. M1363/M1364 screens used other reply policies and did not evaluate terminal decisions. This test isolates the current model from search depth, support, trials, and clock.

## Cohort

Use only public SearchAgent views from M1372. Build the M1381 eligible source-cluster set, M1383's 100-cluster set, and M1386's deterministic 48-cluster validation set from public identifiers/views. Exclude all their clusters. Hash-order the remaining distinct eligible clusters by `M1387|cluster|<seed>`. The first cluster is activation smoke only; the next eight are the outcome cohort. Select one public root per cluster by lowest SHA256 of `M1387|root|<seed>|<turn>` among M1381-eligible rows. Do not inspect terminal outcomes, rack assignments, or future actions for selection. If fewer than nine remain, stop before action selection.

## Arms and activation

Same SearchAgent parameters in both arms: depth 1, equity top-six, six candidates, four trials, exact-endgame threshold 6 (inactive on these bag >=7 roots), 1,800 ms rollout cap, score-sacrifice guard enabled, same per-root RNG seed and all other defaults. Control is `reply_eval=max_score`; candidate is `reply_eval=level5_mix`. Run both arms on the reserved smoke root first. Require both actions legal and in equity top-six, `level5_mix` route/semantics confirmed, and each decision <=2,050 ms. If activation fails, stop without outcomes. Then lock actions for all eight roots before drawing any hidden world; require p95 <=2,000 ms and max <=2,050 ms per arm. Record actual latency and completed trial counts.

## Terminal screen

For each locked root draw four independent hidden worlds without replacement from the public unseen multiset. Apply both fixed actions to each same world; continue both branches with the frozen M1378 static-equity rank-one continuation and paired continuation RNG. Save aggregate W/D/L and spread only; never serialize hidden rack/bag assignments. Primary is candidate-minus-control match points, averaged within source cluster; 20,000 cluster bootstrap resamples. Secondary are W/D/L, spread, action changes, per-arm decision time, and projected game-total chooser time using 12.307 SearchAgent decisions/game.

Fresh engine seeds: 138710001-138710008. Fresh world seeds: 138720000-138720031. Bootstrap seed: 138730001. No external-match seeds or outcomes are involved.

Advance only if mean match-point delta >= +0.02/root and 95% cluster-bootstrap lower bound >0, with activation, legality, and clock gates passing. A pass permits a separate fresh-seed serious-opponent comparison only; it cannot change the champion default. Failure/inconclusive closes with no default change and no post-result retuning.
