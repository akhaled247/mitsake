# M1157 actual score contribution decomposition

Across 80 M1126 depth-2 games (40 paired clusters), Mitsake scored more move points than Quackle on average in early and middle play, but lost games show a different structure. In the 36 Mitsake losses, early-phase Mitsake-minus-Quackle move points were **-44.8** (cluster-bootstrap 95% CI **[-68.6,-21.9]**): bingo points contributed **-64.1** ([-97.5,-33.1]) while ordinary plays contributed **+19.3** ([+0.4,+39.7]). Middle-phase total was **-16.0** ([-35.9,+5.0]), with bingo points **-28.5** ([-52.2,-4.4]) and ordinary points **+12.6** ([+1.6,+24.0]). Endgame point gap was **-17.6** ([-28.3,-7.0]), almost entirely bingo points. In 44 wins, Mitsake led on early and middle bingo points.

This descriptive split prioritizes bingo outcomes in losing games over ordinary scoring as the next forensic target. It does not show whether rack quality, board access, or opponent draw caused the bingo deficit, and outcome-stratified analysis is not causal. Next determine whether Quackle's bingos in Mitsake losses were already legal before Mitsake's immediately preceding move. No engine/default/seed changed.

Artifacts: `M1157_score_contribution_results.json`, `M1157_score_outcome_stratification.json`, and diagnostic source. The latter uses a 40-cluster bootstrap; all 80 game traces were locally replay-read.
