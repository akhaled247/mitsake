# M1185 CPU self-play throughput probe

**Status: preregistered feasibility measurement.** Recent public work reports that global-attention evaluation plus W/D/L and opponent-behavior auxiliary targets improved Scrabble play, while its first transformer did not improve until the training target changed. Mitsake's existing 600-game leaf screen has only 14,450 training positions. Before building another learned evaluator, measure local CPU data-generation throughput.

Generate exactly 120 complete NWL23 games using the existing native top-k static self-play recipe: 40 games each with greedy top-2, stochastic top-4, and stochastic top-8. Use four local worker processes and internal seeds `118500000` through `118500119`; these are training-data seeds, not match seeds. Preserve all rows locally and verify every game terminates under the existing ply cap with legal engine actions and tile conservation.

Record end-to-end wall time, complete games/hour, positions/hour, rows per game, and input/runtime hashes. This is a short scaling estimate, not a strength or model result. A throughput estimate below **100,000 games/hour** implies a 27-million-game dataset would take over 11 days on this machine and makes brute-force reproduction of that scale a poor immediate route. No engine/default changes, official seeds, external calls, or strength claims.

Runner: `mitsake/scripts/m1185_cpu_selfplay_throughput_probe.py`.
