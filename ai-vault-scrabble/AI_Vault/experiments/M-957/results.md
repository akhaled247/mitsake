# M-957: 8-trial root-value uncertainty / selection stability

All 20 reserved NWL23/WESPA public states (seeds 20298795–20298814, one state after 12 Greedy plies) passed integrity. Production `equity_score_union` support was evaluated on 48 shared hidden-rack worlds in six independent 8-world blocks. Actual hidden opponent racks were not used. Native two-ply values only; not match outcomes.

## Primary

Pairwise same-move agreement among the six block-selected moves, mean across 20 seed clusters: **0.417** (95% t CI **[0.269, 0.565]**).

## Secondary

- All six blocks agreed in **2/20** positions (Wilson 95% CI **[0.028, 0.301]**).
- Mean modal-block frequency: **0.600** (95% CI **[0.475, 0.725]**). Mean distinct block winners: **3.05** (95% CI **[2.35, 3.75]**).
- Half-sample cross-fit regret: **+3.68** points/decision (95% CI **[1.31, 6.05]**).
- Production-selected 48-world mean: **26.18** (95% CI **[15.10, 37.25]**). Median rank among support by 48-world mean: **1**. Fraction of 8-world blocks that selected the production move: **0.475** (95% CI **[0.294, 0.656]**). Production minus modal-winner 48-world mean: **−1.78** (95% CI **[−3.24, −0.33]**).
- Mean pairwise Spearman of the six block-mean ranking vectors: **0.512** (95% CI **[0.430, 0.594]**).
- Legal-root count median **246.5** (range 46–1190). Production support median **17** (range 15–20). Block winners were in production support **20/20** by construction.
- Reply-score cost, production minus modal winner: **+0.98** (95% CI **[−0.11, +2.07]**).
- Mean per-position wall: **9.89 s**. Panel evaluate wall: **197.9 s**.

## Interpretation

M948 defined no numeric instability threshold; none is invented here. Endpoints are **descriptive**. The primary interval lies well below 1, all-six agreement is rare, and cross-fit regret’s interval excludes 0. On this ply-12 cohort, independent 8-world samples of the same production support often disagree on the selected move. That is qualitative evidence of **8-trial sampling instability**, not a promotion or default-change warrant.

A later intervention (more trials, common-world sampling, or another frozen allocator) needs its own preregistered comparison. This panel does not measure Macondo strength or engine throughput.

## Integrity and freeze

- Git HEAD `e72ac1e086de7fa65fa07970a771132f2d348253`. Working-tree `search.rs` SHA-256 `6b9f09c883f18fa7ef7dd1143483f510bab36c61d7e4310a3e7c93b3d22a274d` (not HEAD `2432fde24be8e4ab051a2ea6678fa1cb22b448ab868bb4b34f2955b8ec61ccc4`).
- Lexicon SHA-256 `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`.
- Positions SHA-256 `12919df313839bb4f546f69e171b3db8100e8e080bd8042e8fc3332ff05bbd68`.
- Extension SHA-256 `08c0989a0b0132600a50b41c6d49ce77e064ffbb11cf9faeeffec10d8eb34254`.
- Analyzer self-test PASS; seedless native smoke PASS. M948 CLI not invoked.

No engine source, defaults, or preexisting dirty files were modified for this diagnostic.
