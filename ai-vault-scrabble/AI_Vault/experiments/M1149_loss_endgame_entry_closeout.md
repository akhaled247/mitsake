# M1149 M1126 loss endgame-entry audit

**Routing result: investigate late-phase conversion next.** All 80 audited M1126 depth-2 games reached a Mitsake decision with bag <=7. Among 36 losses, Mitsake held a positive score lead at that first late-entry decision in **20 games (55.6%)**, with cluster-bootstrap 95% interval **[40%,70%]**. Those 20 entry leads ranged from +5 to +198; terminal spreads ranged from -14 to -194. The positive-entry-lead share was 23/44 (52.3%) among wins. Mean entry lead was +17.4 in losses and +15.1 in wins.

This is descriptive, not a causal endgame diagnosis: a lead at bag <=7 can still be erased by unseen rack quality, the opponent's remaining play, and terminal rack adjustment. It does show that a majority of losses were not already behind when Mitsake first entered this late phase, so the next useful audit is to trace how those 20 leads reversed (opponent bingos, ordinary scoring, or terminal rack points) before choosing an endgame change.

Artifacts: `M1149_loss_endgame_entry_preregistration.md`, `M1149_loss_endgame_entry_diagnostic.py`, frozen fixtures, and results JSON. No engine source/default/seed changed.
