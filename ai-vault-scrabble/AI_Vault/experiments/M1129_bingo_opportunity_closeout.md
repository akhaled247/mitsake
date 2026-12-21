# M1129 M1126 bingo opportunity diagnostic

**Finding: the observed bingo-rate gap is almost entirely opportunity frequency, not failure to select a legal bingo.** This retrospective analysis replayed all 1,893 Mitsake public decision-start positions from the M1126 control and depth-2 arms, generated the legal plays, and counted all-tile placements.

| Arm / outcome | Decisions | Positions with a legal bingo | Bingo selected | Conversion when available |
|---|---:|---:|---:|---:|
| Control, Mitsake wins | 500 | 112 (22.4%) | 112 | 100.0% |
| Control, Mitsake losses | 441 | 50 (11.3%) | 50 | 100.0% |
| Depth 2, Mitsake wins | 529 | 111 (21.0%) | 110 | 99.1% |
| Depth 2, Mitsake losses | 423 | 50 (11.8%) | 49 | 98.0% |

Where a bingo existed, it tied or beat the best immediate-score play in every observed position. Thus the bingos-per-move difference in M1126 loss games (Quackle 23.04/100 vs Mitsake 11.58/100 in the candidate arm) is not explained by Mitsake routinely overlooking available bingos. The data instead points toward rack/opponent tile distribution or board opportunity frequency. Outcome conditioning is retrospective and confounded; these are descriptive associations, not causal estimates.

Runtime was 195.14 s for Python legal move generation across both arms. No engine source or defaults changed; no seeds or games were used. Next diagnostic: replay the same racks on an empty board to separate rack-intrinsic bingoability from board-lane/cross-check constraints, then inspect opponent unseen-tile depletion if that separation leaves a rack opportunity gap.

Artifacts: `M1129_bingo_opportunity_diagnostic.py` and `M1129_bingo_opportunity_results.json`.
