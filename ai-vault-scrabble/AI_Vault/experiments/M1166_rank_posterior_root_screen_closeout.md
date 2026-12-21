# M1166 closeout: rank likelihood did not transfer to root choices

**Result: NO ADVANCE.** The frozen public cohort contained 20 views from 10 M1126 control clusters, balanced 10 early and 10 middle. Each arm used 64 common proposal worlds per view; legal-action and public tile-transition checks passed, and retrospective Quackle racks were only read after public fixtures and roots were frozen.

The geometric-rank posterior (`lambda=0.262`) and existing T=3 softmax selected the same root on all 20 views. Mean restricted-root regret was **0.536 points** for both arms; rank-model reduction was **0.000**, cluster-bootstrap 95% CI **[0.000, 0.000]**, with 0 root changes. The preregistered 0.25-point, positive-CI, and minimum root-change gates failed. Uniform posterior regret was 0.965 points. Tile-count Brier was descriptively 0.2076 for rank vs 0.2100 softmax and 0.2097 uniform; this small secondary difference did not change decisions and has no confirmatory status.

No production code/default changed. This is a small retrospective one-reply max-score proxy on a restricted six-root set, not win probability or strength. Candidate rank evaluation was Python research code and took roughly ten minutes for 20 views; no production latency inference. Artifacts: preregistration, public fixture freeze, runner, progress log, and `M1166_rank_posterior_root_screen_results.json`.
