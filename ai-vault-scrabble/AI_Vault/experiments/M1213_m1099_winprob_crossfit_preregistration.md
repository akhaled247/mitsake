# M1213 M1099 out-of-cluster win-probability calibration diagnostic

**Class: retrospective exploratory model validation. No confirmatory or playing-strength claim.** M743's one-shot fresh-data collector failed before producing any model, but its fixed surface and fitting method remain available. M1213 asks whether that surface transfers to the separate, integrity-passed M1099 Macondo SIMMING panel. M1099 outcomes were previously disclosed for match reporting, so this analysis is development evidence and cannot validate a competitive improvement.

## Frozen question and metric

Compare the fixed M743 surface `tau=8, alpha=18, beta=8` with the same bounded three-parameter probit fit, evaluated by leave-one-seed-cluster-out cross-fitting. For each of the 20 M1099 seed clusters, fit on the other 19 clusters and score the held-out cluster. Do not select features, bounds, link, optimizer, or fitting objective from these results.

For a search-player `completed_decision`, use only `public_view_before`: `margin = score[player] - score[1-player]` and `tiles_unseen = bag_count + opponent_rack_size`. Label the state by that game's final search-player result: win=1, draw=0.5, loss=0. Exclude states with zero unseen tiles. Average state loss within each game, then average the two seat-swapped games equally within seed cluster. Compare candidate-minus-fixed log loss (primary) and Brier loss (guardrail). Bootstrap 20 paired seed clusters with 10,000 PCG64 resamples, bootstrap seed `12130001`.

The predictive hypothesis is supported only if the log-loss 95% interval upper endpoint is below zero and the Brier interval upper endpoint is at most +0.005. Evidence against useful calibration is a log-loss interval lower endpoint at least zero or a Brier interval lower endpoint above +0.005. Otherwise the result is inconclusive. Report all 20 fold coefficients and state/game/cluster counts; do not refit after viewing results.

## Integrity constraints

- Read only M1099 `completed_decision` rows for `agent_id=search`, `arm=champion`, with a valid actor-public `public_view_before`, plus the corresponding completed-game result and integrity summary.
- Require 40 completed, non-truncated games, exactly game indices 0 and 1 for each of 20 unique seed clusters, and at least one eligible public state in each game.
- Recompute margin from public scores and require equality with `spread_search_before`; recompute unseen tiles from public bag and opponent rack size. Reject hidden racks, hidden bag order, and any row without the actor-public view.
- Do not run games, reserve or reuse seeds, read M1099 private-state artifacts, or infer strength. No engine defaults or files change from a predictive result alone.

The M1099 source/provenance and its 40-game integrity summary are the inputs. Script and results must record SHA-256 hashes of both JSONL files and the current calibration module. No M743 seeds or partial M743 outcomes are used.
