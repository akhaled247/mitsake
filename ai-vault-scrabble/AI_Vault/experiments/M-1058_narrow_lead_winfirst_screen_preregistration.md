# M-1058 narrow-lead win-first action screen

**Question.** On fresh reachable bag-empty positions with narrow public leads, does a bounded win/draw-first action improve the exact W/D/L category over the champion's selected action?

**Frozen cohort.** `M-1058_frozen_positions.json` freezes the entire eligible pool of eight unique M955 independent-sampling search-seat views, ordered by seed/turn. All are from complete archived games, have empty bags, 7–10 rack tiles, and absolute current public lead ≤35. Keys are disjoint from M1056/M1057. No hidden rack or future game state is supplied to either solver. No position is replaced.

**Arms.** For each view, the prototype runs the full legal root with a 1,500 ms win-first budget: prove `margin>=1`, then `margin>=0`, else loss; timeout returns a legal immediate-score fallback tagged unproven. The champion action is selected with native depth-1 6 candidates ×4 trials, threshold6. Evaluate the continuation after each selected action with the same 1,500 ms null-window value proof from the original player's perspective. Record proof category, completion, fallback provenance, nodes, external wall, root and continuation actions, and legality. A category comparison is available only when both actions have completed value proofs. No full-spread search is required for this W/D screen.

**Gate.** At least 6/8 root proofs and paired action-value proofs must complete; every completed root category must agree with its selected-action value proof; all actions must apply legally. A strict W/D improvement is one category-rank increase (loss < draw < win) by win-first. Advance to a fresh registered local seat-swapped comparison only with at least two strict improvements and zero category regressions among the eight positions. Otherwise retain the prototype only as diagnostic code or scoped-revert it; no games or seed reservation. No strength claim from this screen. M1038 remains held.

**Artifacts.** Native prototype API `solve_endgame_outcome_bounded` plus targeted `prove_endgame_outcome_bounded`; runner `mitsake/scripts/m1058_narrow_lead_winfirst_screen.py`; profile `M-1058_profile.json`.
