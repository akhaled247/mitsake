# M1175 closeout: first-Mitsake-turn rack bingoability

**Finding: the rack-intrinsic opportunity gap is already visible on the first Mitsake turn.** The first-turn rack has had no prior Mitsake play or refill, although the opponent may have made the opening move. The analysis used one first Mitsake turn per M1126 game: **160 games total**, 80 per arm.

| Arm / final outcome | Games | First rack bingoable on empty board | Bingo legal on current board |
|---|---:|---:|---:|
| Control wins | 43 | 10 (23.3%) | 13 (30.2%) |
| Control losses | 37 | 3 (8.1%) | 3 (8.1%) |
| Depth-2 wins | 44 | 11 (25.0%) | 13 (29.5%) |
| Depth-2 losses | 36 | 2 (5.6%) | 4 (11.1%) |

For depth 2, first-rack empty-board bingoability differed by **+19.4 percentage points** (win minus loss; 40-cluster bootstrap 95% CI **[+3.5,+36.0]**). Current-board opportunity differed by **+18.4 points** (**[+0.1,+37.5]**). Control showed the same direction: empty-board **+15.1 points** (**[+0.7,+30.5]**), current board **+22.1 points** (**[+5.0,+40.3]**).

This indicates that outcome-associated rack opportunity was present before Mitsake's own first action in these archived games. It does not show that initial rack quality caused the outcomes, and it does not identify a policy improvement: the split is retrospective and may reflect random rack luck or other correlated game conditions. It weakens the hypothesis that the later bingo-opportunity gap arose solely from Mitsake's in-game leave decisions. No engine source/defaults, games, or match seeds changed.

Artifacts: `M1175_first_mitsake_rack_bingoability_preregistration.md`, `M1175_first_mitsake_rack_bingoability_diagnostic.py`, and `M1175_first_mitsake_rack_bingoability_results.json`.

Follow-up M1176 found no excess immediate-score regret in depth-2 losses versus wins; their lower first-turn legal score maximum tracks the same rack-opportunity association. See `M1176_first_turn_score_opportunity_closeout.md`.
