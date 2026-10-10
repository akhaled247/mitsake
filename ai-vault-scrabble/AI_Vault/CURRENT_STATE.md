# Current state

Updated: 2026-10-10, end of the first implementation session.

Success level: **2, correct foundation.** The program runs. Rules, scoring, and move generation pass the tests below. Level 3 is not met: the leave heuristic did not beat maximum immediate score (HY-001, inconclusive).

## What runs

- Package: `ai-vault-scrabble/scrabble_engine`, version 0.1.0.
- Lexicon: ENABLE, 168,551 words of length 2–15, file `lexicons/enable1.txt`. Not CSW24.
- Agents: `random` (uniform among plays), `uniform` (plays + exchanges + pass), `greedy`, `heuristic`, `search` (seeded two-ply sample).
- CLI: `new`, `show`, `rack`, `moves`, `score`, `best`, `play`, `exchange`, `pass`, `analyze`, `selfplay`.
- Default endgame: WESPA Rules V5.1 §5.1.4(a)(i), double the opponent's rack added to the player who goes out. `--endgame transfer` selects §5.1.4(a)(ii).

## Tests

`python -m pytest` from `ai-vault-scrabble`: 33 passed in 2.22 s on the final tree. Coverage that exists:

- Tile bag sums to 100, two blanks, premium counts 8 TW / 17 DW / 24 DL / 12 TL, board symmetry.
- Hand scores: center `AT` = 4, the HELLO-shaped line = 24, blank on the center = 2, existing letter does not reuse a premium, bingo `RETAINS` = 64, two double-word squares = 78, two triple-word squares = 81, parallel `ON` under `AT` = 8.
- Generator matches an independent enumerator on small racks, including hooks, bridges, and parallel plays. Opening `AT`/`TA` produces 8 moves.
- Six passes deduct both racks. Going out uses the selected endgame rule. Exchange draws replacements before the old tiles return to the bag. Save/load restores the bag and the RNG. `PublicView` has no opponent-rack field.
- A full tiny-lexicon game keeps 100 tiles and 2 blanks. CLI `new` / `show` / `moves` / `pass` / `selfplay` work.

## Measurements (this machine)

- ENABLE load 1.027 s. Opening generation 672 moves in 0.038 s. Second-turn generation 415 moves in 0.043 s.
- One greedy-vs-heuristic game, seed 2: 2.42 s, 23 turns. Excluded from HY-001.
- HY-001 and HY-002: see `BASELINE_RESULTS.md`.
- Search probe, seed 7, 5 candidates, 4 trials: 1.938 s, chose `H8 PIBAL 20`. About 10 opponent replies per second. Not a match result.

## Not done

No CSW24 lexicon, no Quackle or Macondo opponent, no endgame solver, no trained model, no challenge rule, no clock. The code license has not been chosen by the project owner.
