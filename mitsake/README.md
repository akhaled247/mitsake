# mitsake

Local English Scrabble research engine. Agent memory and experiment vault: [`../ai-vault-scrabble/AI_Vault/`](../ai-vault-scrabble/AI_Vault/). Project goal: **strongest open-source Scrabble engine** on reproducible Macondo ladder benchmarks (Stockfish-of-Scrabble ambition), then progress toward elite human play. The rules follow WESPA tournament play where this version implements them: 15×15 premiums, the English 100-tile set, a 50-point bingo, exchanges only when at least seven tiles remain in the bag, six consecutive zero scores, and the WESPA-recommended going-out adjustment (the player who goes out adds twice the opponent's rack value; the opponent's score stays put). The alternative transfer adjustment is available with `--endgame transfer`.

This is not a CSW24 engine. The default lexicon is **NWL23** (`lexicons/nwl23.txt`, exported from Macondo `NWL23.kwg`). See `lexicons/NWL23_ATTRIBUTION.txt`. Legacy ENABLE word lists remain for optional regression panels.

## Run

From this directory, with Python 3.11+:

```text
python -m pytest
python -m scrabble_engine new --seed 1 --out game.json
python -m scrabble_engine show --game game.json
python -m scrabble_engine moves --game game.json
python -m scrabble_engine best --game game.json --agent heuristic
python -m scrabble_engine best --game game.json --agent search --decision-budget-ms 2500
python -m scrabble_engine play --game game.json --at 8H --word HELLO
python -m scrabble_engine exchange --game game.json --tiles AE
python -m scrabble_engine pass --game game.json
python -m scrabble_engine analyze --game game.json --candidates 5 --trials 4
python -m scrabble_engine analyze --game game.json --decision-budget-ms 2500
python -m scrabble_engine selfplay --games 20 --seed 20261010 --agent-a heuristic --agent-b greedy
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 20 --seed 20261010 --json-out match_report.json
```

Optional: set `SCRABBLE_NATIVE=1` when the `scrabble_native` wheel is installed to use the Rust movegen backend for max-score / best-play helpers. Champion panels: `python scripts/run_strength_panel.py --base-seed 20261601 --games 40 --search-engine rust` — this sets `SCRABBLE_ENGINE=rust`, which enables native movegen on the champion path without also passing `--native-movegen` (use `--native-movegen` only when you need `SCRABBLE_NATIVE=1` while search stays on Python).

The NWL23 KLV2 leave table is not bundled in the repository. Mitsake uses the repository-root Macondo cache when present. To select another already-authorized local copy, set `MITSAKE_NWL23_KLV2_PATH`; Python and native evaluation and parity tests use that same path. Without a table at either path, NWL23 leave evaluation uses the documented handcrafted fallback. Keep restricted assets within their authorized local scope; do not transfer them to cloud.

A lowercase letter in `--word` is a blank. Coordinates use the usual convention: `8H` is horizontal from row 8 column H, and `H8` is vertical from that square. The word is the whole main word, including letters already on the board.

Agents: `random`, `uniform`, `greedy`, `heuristic`, `search`.

`search` is a seeded two-ply sample. It draws the opponent's rack from the combined unseen tiles. It does not see the real hidden rack.

`best` and `analyze` accept `--decision-budget-ms` for an opt-in cooperative total decision budget on the native depth-1 search (`SCRABBLE_ENGINE=rust`), including bounded exact-endgame work. The budget must exceed 15 ms; the engine reserves 15 ms for finalization. Root generation remains complete, and rollout interruption is checked between complete trials; when interrupted, the engine keeps the legal equity-ranked fallback. One in-flight trial and complete root generation can overrun the budget, so this is not an operating-system hard stop. Omitting the option preserves the existing search behavior.

Project memory for the next session is in `AI_Vault/README.md`.

Product intent, spec, and six-month strength plan: [`../docs/intent/scrabble-ai.md`](../docs/intent/scrabble-ai.md) (see also `docs/spec/` and `docs/plan/`).
