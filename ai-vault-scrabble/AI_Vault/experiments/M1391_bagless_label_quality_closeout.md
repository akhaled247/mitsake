# M1391 closeout — exact bagless label screen infeasible at the current solver limit

## Result

Closed without a value-head fit. All **100** fresh M1122-policy self-play games reached an unfinished bag-empty state, but **90/100** had more than the exact outcome solver's registered 10 combined-rack limit. Of the 10 eligible states, the 100 ms bounded solver completed **4** proofs (40% eligible coverage) and left 6 unknown. The four completed proofs changed **0/4** static game outcomes and **0/89** same-game prefix labels, including **0/28** close-margin labels. Four proofs are far below the preregistered minimum of 20; this does not estimate label error prevalence.

The four complete proofs used 955 nodes total; native median/p95 was 16.41/57.77 ms and host p95 was 58.45 ms. Independently recomputed static final settlement matched `Game.scores` in all 100 games. Fresh seed range: 139100101–139100200. No training or match seeds used. No model or default changed.

## Interpretation and next route

The main blocker is proof eligibility, not solver speed on eligible states. Do not loosen the 10-tile limit or raise the per-proof budget post-result. A larger solver or a separately preregistered endgame population would be a new question. The label-correction route is closed for this screen.

Next, test the distinct M1392 estimator idea: stratify terminal evaluations by an outcome-blind cheap margin proxy to reduce variance in paired match-point differences, while charging proxy cost and preserving inclusion weights. It is an experiment-efficiency route only; it does not validate any prior failed engine candidate.

Evidence: `M1391_source_freeze.json`, `M1391_game_progress.jsonl`, and `M1391_results.json`. The M1122 label motivation is supported by Del Solar's first-party research report, but M1391 itself did not establish a label-correction benefit.
