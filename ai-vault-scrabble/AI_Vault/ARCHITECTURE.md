# Architecture

One Python package, `scrabble_engine`. No network calls at runtime.

| Module | Role |
| --- | --- |
| `tiles.py` | English values, 100-tile bag, blank identity |
| `board.py` | 15×15 grid and the standard premium map |
| `lexicon.py` | Word set plus a trie. Loader drops words outside length 2–15 |
| `rules.py` | Legality and scoring. Premiums apply only to squares covered this turn. Bingo +50 after multipliers |
| `moves.py` | Trie scan from anchors, with perpendicular cross-checks. Exchanges and pass live here too |
| `evaluate.py` | Placeholder leave values and the triple-word exposure penalty |
| `game.py` | Bag, racks, turn, WESPA endings, JSON save/load. `PublicView` hides the opponent rack |
| `agents.py` | Random, greedy, heuristic, two-ply search |
| `benchmark.py` | Alternating-start series and the score-rate summary |
| `cli.py` | The commands in the project README |

A play is a list of new tiles on one row or column. The scorer expands through letters already on the board, checks the main word and every new cross-word, and rejects a gap, a missed center on the opening, or a floating word.

The generator's anchors are empty squares next to a tile, or the center on an empty board. A line with no anchor is skipped. Horizontal and vertical passes both run; a one-tile play that is legal on both axes is stored once. This is the Appel and Jacobson anchor idea as a direct trie walk. It is not a GADDAG (D-003).

Search copies the board, samples a rack from the unseen letter counts, and lets that sample play a greedy reply. The root move is the best mean of `our score − reply score + leave`. The real opponent rack is not an argument.

`Game.apply` checks the tile total is 100 and the blank total is 2 after every move. Exchange removes tiles, draws the same number, then returns the old tiles and shuffles. That matches WESPA's "draw before you put the unwanted tiles back" order, so the player cannot redraw the tiles just exchanged.

Not in this design: a clock, a challenge (phonies never hit the board), a neural net, an endgame transposition table, or a GADDAG.
