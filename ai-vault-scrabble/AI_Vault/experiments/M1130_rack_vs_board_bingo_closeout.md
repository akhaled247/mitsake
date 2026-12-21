# M1130 rack-intrinsic bingoability vs board constraints

**Finding: both rack composition and board geometry differ descriptively between M1126 candidate wins and losses; rack composition accounts for the larger observed gap.** Replayed all 952 Mitsake decision-start positions in the M1126 depth-2 arm. For every same rack, legal plays were generated on the actual board and on a fresh empty board. Empty-board all-seven placements proxy rack-intrinsic bingoability; actual-board all-seven placements measure legal bingo opportunities.

| M1126 outcome | Positions | Rack-intrinsic bingoable | Actual-board bingo opportunity | Rack bingo blocked by board |
|---|---:|---:|---:|---:|
| Mitsake wins | 529 | 95 (18.0%) | 111 (21.0%) | 18/95 (18.9%) |
| Mitsake losses | 423 | 41 (9.7%) | 50 (11.8%) | 13/41 (31.7%) |

The rack-intrinsic gap is 8.3 percentage points; the board-block rate is also higher in losses. Existing board geometry enables some additional bingos: 34 win positions and 22 loss positions had a board-enabled bingo even though the rack had no empty-board seven-tile word. Because these are retrospective outcome strata, they do not establish that rack choice or board geometry caused the game result. The larger next question is whether this association persists by game phase and in matched control/candidate clusters.

Runtime was 155.84 s using Python legal move generation. No production files/defaults or seeds changed. Artifacts: `M1130_rack_vs_board_bingo_diagnostic.py` and `M1130_rack_vs_board_bingo_results.json`.
