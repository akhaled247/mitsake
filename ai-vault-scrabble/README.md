# ai-vault-scrabble

Local English Scrabble research engine. The rules follow WESPA tournament play where this version implements them: 15×15 premiums, the English 100-tile set, a 50-point bingo, exchanges only when at least seven tiles remain in the bag, six consecutive zero scores, and the WESPA-recommended going-out adjustment (the player who goes out adds twice the opponent's rack value; the opponent's score stays put). The alternative transfer adjustment is available with `--endgame transfer`.

This is not a CSW24 engine. The bundled lexicon is the public-domain ENABLE list. See `lexicons/ENABLE_ATTRIBUTION.txt`. Results on ENABLE are not tournament results.

## Run

From this directory, with Python 3.11+:

```text
python -m scrabble_engine.web_server
```

Then open **http://127.0.0.1:8765/** in a browser to play against the engine (you are player 0). Optional flags: `--port`, `--host` (defaults to localhost only). For faster AI search when the native wheel is installed, start the server with `SCRABBLE_NATIVE=1` in the environment.

```text
python -m pytest
python -m scrabble_engine new --seed 1 --out game.json
python -m scrabble_engine show --game game.json
python -m scrabble_engine moves --game game.json
python -m scrabble_engine best --game game.json --agent heuristic
python -m scrabble_engine play --game game.json --at 8H --word HELLO
python -m scrabble_engine exchange --game game.json --tiles AE
python -m scrabble_engine pass --game game.json
python -m scrabble_engine analyze --game game.json --candidates 5 --trials 4
python -m scrabble_engine selfplay --games 20 --seed 20261010 --agent-a heuristic --agent-b greedy
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 20 --seed 20261010 --json-out match_report.json
```

A lowercase letter in `--word` is a blank. Coordinates use the usual convention: `8H` is horizontal from row 8 column H, and `H8` is vertical from that square. The word is the whole main word, including letters already on the board.

Agents: `random`, `uniform`, `greedy`, `heuristic`, `search`.

`search` is a seeded two-ply sample. It draws the opponent's rack from the combined unseen tiles. It does not see the real hidden rack.

Project memory for the next session is in `AI_Vault/README.md`.
