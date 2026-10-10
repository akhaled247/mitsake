# Next actions

Do these in order. Do not refit `TILE_LEAVE` or `OPEN_TW_PENALTY` on the HY-001 games.

1. Profile one `SearchAgent` decision and record the function times in `experiments/`.
   ```text
   cd C:\GitHub\scrabble\ai-vault-scrabble
   python -m cProfile -s cumtime -m scrabble_engine analyze --game AI_Vault/experiments/sample_opening.json --candidates 5 --trials 4
   ```
   `sample_opening.json` is the seed-7 opening, before any move.
2. If the trie walk or `score_placements` dominates, speed that up in Python and re-time the same command. The language-reassessment trigger is 50 opponent replies per second on this CPU. The 2026-10-10 probe was about 10. Do not install Rust or Go until a profile says the interpreter, rather than the algorithm, is the limit. `rustc`, `go`, and `g++` were absent on 2026-10-10.
3. Add an endgame solver that sees only the unseen multiset, and test it on constructed positions with a known exhaustive value. Start when the bag is empty and both racks are small.
4. HY-003 stays closed until step 2 makes a 30-game two-ply match practical. A 2-second decision is too slow for that sample.
5. Keep CSW24 out of the repo. Add a loader path that reads a local file the user already has the right to use, and label every result with the lexicon name.
6. A Level 4 result needs an external opponent. Quackle (C++, GPL-3.0-or-later) and Macondo (Go, GPL-3.0) were not built here because the compilers are missing.

Resume command for a new session:

```text
Read C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\README.md, CURRENT_STATE.md, and NEXT_ACTIONS.md. Continue from action 1. Do not retune the HY-001 heuristic on the existing 30 games.
```
