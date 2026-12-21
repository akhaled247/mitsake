# M1158 Quackle bingo immediate-enablement diagnostic

Across the 80 M1126 depth-2 games, Quackle made 168 seven-tile plays. For 162 with an immediately preceding Mitsake turn, the exact Quackle bingo placement was checked against the board before that Mitsake move using Quackle's recorded rack. This rack is used only retrospectively to test legality.

In 36 Mitsake losses, 32/96 (33.3%, 40-cluster bootstrap 95% CI [23.7%,42.7%]) of Quackle bingos were not legal before Mitsake's immediately preceding play. In 44 wins, 24/66 (36.4%, CI [27.1%,45.2%]) were newly legal. There is no loss enrichment. Newly legal bingo mean scores were 79.5 in losses and 73.2 in wins. Thus immediate board opening precedes many Quackle bingos but does not distinguish losing games from winning games in this panel.

This test is exact for the recorded rack and placement but is not causal attribution; another prior placement might also enable the play, and losing-state differences can be cumulative. Do not introduce a simple board-opening penalty from this result. Next inspect the rack-inference route for a genuinely new behavior-conditioned model, because public-uniform bingo exposure and one-turn tie-breaks failed. No source/default/seed changed.

Artifacts: `M1158_quackle_bingo_preceding_move_diagnostic.py` and `M1158_quackle_bingo_preceding_move_results.json`.
